import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LogisticRegression
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "47", "name": "MAR Analysis (Missingness Indicators)", "name_tr": "MAR Analizi (Eksiklik Göstergeleri)",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MAR",
    "description": "Her değişken için eksiklik göstergesi bağımlı değişken, gözlemlenen değerler bağımsız değişken olarak logistik regresyona sokulur. Anlamlı katsayılar MAR mekanizmasını gösterir.",
    "pros": ["Mekanizma tanıya yardımcı", "Yorumlanabilir"],
    "cons": ["MNAR ile MAR ayırt edemez"],
    "reference": "Little & Rubin (2020); Sterne et al. (2009) BMJ",
    "complexity": "Düşük", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {}


def get_params_ui() -> Dict[str, Any]:
    st.info("Eksiklik mekanizmasını logistik regresyon ile analiz eder (doldurmaz).")
    return {}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()

    if not num_cols:
        return df_result, {"total_filled": 0}

    results = {}
    for target_col in num_cols:
        missing_mask = df[target_col].isnull()
        if not missing_mask.any() or missing_mask.all():
            continue
        feature_cols = [c for c in num_cols if c != target_col]
        if not feature_cols:
            continue

        X = df[feature_cols].copy()
        X_filled = X.fillna(X.mean())
        y = missing_mask.astype(int).values

        if y.sum() < 3 or (~missing_mask).sum() < 3:
            continue

        try:
            lr = LogisticRegression(max_iter=1000, random_state=42)
            lr.fit(X_filled.values, y)
            coefs = {f: round(c, 4) for f, c in zip(feature_cols, lr.coef_[0])}
            results[target_col] = {
                "logistic_intercept": round(float(lr.intercept_[0]), 4),
                "coefficients": coefs,
                "n_missing": int(missing_mask.sum()),
                "pct_missing": round(100 * missing_mask.mean(), 2),
            }
        except Exception:
            results[target_col] = {"error": "Logistic regression failed"}

    # Mean imputation so tab 3 can compare
    for col in num_cols:
        mask = df_result[col].isnull()
        if mask.any():
            df_result.loc[mask, col] = df[col].mean()

    metadata = {
        "mar_analysis": results,
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
