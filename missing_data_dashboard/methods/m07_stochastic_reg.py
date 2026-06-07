import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "07", "name": "Stochastic Regression Imputation", "name_tr": "Stokastik Regresyon Atama",
    "category": "Temel Yaklaşımlar", "assumption": "MAR",
    "description": "Regresyon atamasına tahmin artığı standart hatasından örneklenen rastsal gürültü eklenerek varyans korunur.",
    "pros": ["Varyansı daha iyi korur", "Regresyon atamasından üstün", "MAR altında yansızsız"],
    "cons": ["Tek imputation belirsizliği aktarmaz", "Artık dağılım normallik gerektirir"],
    "reference": "Heitjan & Little (1991), Stat Med; Little & Rubin (2020)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"noise_scale": 1.0, "random_seed": 42}


def get_params_ui() -> Dict[str, Any]:
    noise_scale = st.slider("Gürültü ölçeği (σ çarpanı)", 0.0, 3.0, 1.0, 0.1)
    random_seed = st.number_input("Rastgele tohum", value=42, step=1)
    return {"noise_scale": noise_scale, "random_seed": int(random_seed)}


def _encode_df(df: pd.DataFrame) -> pd.DataFrame:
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
    noise_scale = float(params.get("noise_scale", 1.0))
    rng = np.random.default_rng(int(params.get("random_seed", 42)))

    df_result = df.copy()
    df_enc = _encode_df(df)
    filled = 0

    for col in df.columns:
        missing_mask = df_enc[col].isnull()
        if not missing_mask.any():
            continue
        feature_cols = [c for c in df.columns if c != col]
        df_feat = df_enc[feature_cols].fillna(df_enc[feature_cols].median())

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
            residuals = y_train - model.predict(X_train)
            sigma = float(np.std(residuals, ddof=1))
            noise = rng.normal(0, sigma * noise_scale, size=len(preds))
            df_result.loc[missing_mask, col] = preds + noise
            filled += int(missing_mask.sum())
        except Exception:
            continue

    metadata = {"method": "Stochastic OLS", "noise_scale": noise_scale, "total_filled": filled}
    return df_result, metadata
