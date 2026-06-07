import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "23", "name": "Linear Regression with Missing Covariates",
    "name_tr": "Eksik Kovaryatlı Doğrusal Regresyon",
    "category": "Regresyon Tabanlı Modeller", "assumption": "MAR",
    "description": "Bağımlı değişkeni tahmin eden doğrusal regresyon modeli, eksik bağımsız değişkenler EM ile atandıktan sonra yeniden tahmin edilir.",
    "pros": ["Regresyon çıktısını doğrudan ele alır", "MAR altında tutarlı"],
    "cons": ["Dağılım varsayımlarına bağlı", "Etkileşim terimlerinde zorlanır"],
    "reference": "Little (1992), J Am Stat Assoc",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"target_col": "", "max_iter": 10}


def get_params_ui() -> Dict[str, Any]:
    target_col = st.text_input("Hedef (bağımlı) sütun adı", value="",
                               help="Boş bırakılırsa son sayısal sütun seçilir")
    max_iter = st.slider("EM iterasyon sayısı (kovaryat ataması için)", 5, 50, 10)
    return {"target_col": target_col.strip(), "max_iter": max_iter}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    target_col = params.get("target_col", "").strip()
    max_iter = int(params.get("max_iter", 10))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not num_cols:
        return df.copy(), {"error": "No numeric columns"}

    if not target_col or target_col not in num_cols:
        target_col = num_cols[-1]

    feature_cols = [c for c in num_cols if c != target_col]
    df_result = df.copy()

    # Step 1: Impute missing covariates via EM
    if feature_cols:
        imp = IterativeImputer(max_iter=max_iter, random_state=42)
        df_result[feature_cols] = imp.fit_transform(df_result[feature_cols])

    # Step 2: Impute missing target via regression on imputed features
    target_missing = df_result[target_col].isnull()
    if target_missing.any() and feature_cols:
        train_mask = ~target_missing
        X_train = df_result.loc[train_mask, feature_cols].values
        y_train = df_result.loc[train_mask, target_col].values
        X_pred = df_result.loc[target_missing, feature_cols].values
        model = LinearRegression().fit(X_train, y_train)
        df_result.loc[target_missing, target_col] = model.predict(X_pred)

    metadata = {
        "target_column": target_col,
        "feature_columns": feature_cols,
        "max_iter_em": max_iter,
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
