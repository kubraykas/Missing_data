import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "06", "name": "Regression Imputation", "name_tr": "Regresyon Atama",
    "category": "Temel Yaklaşımlar", "assumption": "MAR",
    "description": "Eksik sütun bağımlı, gözlemlenen diğer sütunlar bağımsız değişken olarak kullanılarak doğrusal regresyon modeli kurulur ve tahmin edilen değerler atanır.",
    "pros": ["Kovaryat bilgisini kullanır", "MAR altında yansızsız"],
    "cons": ["Varyansı hafifletir", "Korelasyonları olduğundan fazla gösterir"],
    "reference": "Buck (1960), J R Stat Soc; Little & Rubin (2020)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {}


def get_params_ui() -> Dict[str, Any]:
    st.write("Regresyon atama için ek parametre gerekmiyor; tüm mevcut sütunlar özellik olarak kullanılır.")
    return {}


def _encode_df(df: pd.DataFrame) -> pd.DataFrame:
    """Label-encode categorical columns for regression features."""
    df_enc = df.copy()
    for col in df_enc.select_dtypes(exclude=[np.number]).columns:
        le = LabelEncoder()
        non_null = df_enc[col].dropna()
        le.fit(non_null.astype(str))
        df_enc[col] = df_enc[col].map(
            lambda v: le.transform([str(v)])[0] if pd.notna(v) else np.nan
        )
    return df_enc.astype(float)


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    df_result = df.copy()
    df_enc = _encode_df(df)
    filled = 0

    for col in df.columns:
        missing_mask = df_enc[col].isnull()
        if not missing_mask.any():
            continue
        feature_cols = [c for c in df.columns if c != col]
        df_feat = df_enc[feature_cols].copy()
        # Fill feature NaNs with column medians for model fitting
        df_feat = df_feat.fillna(df_feat.median())

        train_mask = ~missing_mask
        X_train = df_feat.loc[train_mask].values
        y_train = df_enc.loc[train_mask, col].values
        X_pred = df_feat.loc[missing_mask].values

        if len(X_train) < 2:
            continue
        try:
            model = LinearRegression()
            model.fit(X_train, y_train)
            preds = model.predict(X_pred)
            df_result.loc[missing_mask, col] = preds
            filled += int(missing_mask.sum())
        except Exception:
            continue

    metadata = {"method": "OLS Regression", "total_filled": filled}
    return df_result, metadata
