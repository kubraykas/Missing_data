import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LinearRegression
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "14", "name": "Monotone Missing Data Models", "name_tr": "Monoton Eksiklik Modelleri",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Monoton örüntü (sıralı değişkenlerde eksiklik) için ardışık regresyon uygulanır; her sütun önceki sütunları baz alır.",
    "pros": ["Monoton örüntü için verimli", "Ardışık regresyonlarla uygulanabilir"],
    "cons": ["Sadece monoton örüntü için doğal", "Genel örüntüde zorlama gerekir"],
    "reference": "Little & Rubin (2020); Schafer (1997)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"stochastic": False}


def get_params_ui() -> Dict[str, Any]:
    stochastic = st.checkbox("Stokastik (artık gürültü ekle)", value=False)
    return {"stochastic": stochastic}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    stochastic = bool(params.get("stochastic", False))
    rng = np.random.default_rng(42)

    # Sort columns by missingness rate (ascending) to enforce monotone ordering
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    miss_rates = df[num_cols].isnull().mean().sort_values()
    sorted_cols = miss_rates.index.tolist()

    df_result = df.copy()
    filled = 0

    for i, col in enumerate(sorted_cols):
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        # Use all previous (fully or more-complete) columns as features
        feature_cols = [c for c in sorted_cols[:i] if not df_result[c].isnull().any()]
        if not feature_cols:
            fill_val = df_result[col].median() if not df_result[col].dropna().empty else 0.0
            df_result.loc[missing_mask, col] = fill_val
            filled += int(missing_mask.sum())
            continue
        X_all = df_result[feature_cols].values.astype(float)
        y_all = df_result[col].values.astype(float)
        train_mask = ~missing_mask.values
        X_train = X_all[train_mask]
        y_train = y_all[train_mask]
        if len(X_train) < 2:
            continue
        model = LinearRegression().fit(X_train, y_train)
        preds = model.predict(X_all[missing_mask.values])
        if stochastic:
            residuals = y_train - model.predict(X_train)
            sigma = float(np.std(residuals, ddof=1))
            preds += rng.normal(0, sigma, size=len(preds))
        df_result.loc[missing_mask, col] = preds
        filled += int(missing_mask.sum())

    metadata = {
        "stochastic": stochastic,
        "column_order": sorted_cols,
        "total_filled": filled,
    }
    return df_result, metadata
