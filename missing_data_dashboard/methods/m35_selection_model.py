import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LogisticRegression, LinearRegression
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "35", "name": "Selection Models", "name_tr": "Seçim Modelleri",
    "category": "MNAR ve Duyarlılık", "assumption": "MNAR",
    "description": "Heckman iki aşamalı seçim modeli: (1) eksiklik olasılığı probit ile modellenir; (2) seçim düzeltmesi ile veri modeli tahmin edilir.",
    "pros": ["MNAR için teorik çerçeve", "Seçim sürecini modelar"],
    "cons": ["Tanımlanma varsayımlarına hassas"],
    "reference": "Heckman (1976), Ann Econ Social Meas",
    "complexity": "Yüksek", "mcar_ok": False, "mar_ok": True, "mnar_ok": True,
}
DEFAULT_PARAMS: Dict[str, Any] = {"target_col": ""}


def get_params_ui() -> Dict[str, Any]:
    target_col = st.text_input("Hedef sütun (boş → ilk sayısal sütun)", value="")
    return {"target_col": target_col.strip()}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    target_col = params.get("target_col", "").strip()
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()

    if not num_cols:
        return df_result, {"total_filled": 0}
    if not target_col or target_col not in num_cols:
        target_col = num_cols[0]

    filled = 0
    feature_cols = [c for c in num_cols if c != target_col]

    # Fill feature columns with means
    for col in feature_cols:
        mask = df_result[col].isnull()
        if mask.any():
            df_result.loc[mask, col] = df_result[col].mean()
            filled += int(mask.sum())

    target_missing = df[target_col].isnull()
    if not target_missing.any() or not feature_cols:
        return df_result, {"total_filled": filled}

    # Step 1: Probit selection model — predict P(R=1 | X)
    R = (~target_missing).astype(int)
    X_feat = df_result[feature_cols].values
    try:
        probit = LogisticRegression(max_iter=1000, random_state=42)
        probit.fit(X_feat, R)
        p_obs = probit.predict_proba(X_feat)[:, 1]
        # Inverse Mills ratio
        from scipy.stats import norm
        mills = norm.pdf(norm.ppf(np.clip(p_obs, 1e-9, 1 - 1e-9))) / \
                np.clip(norm.cdf(norm.ppf(np.clip(p_obs, 1e-9, 1 - 1e-9))), 1e-9, None)
    except Exception:
        mills = np.zeros(len(df))

    # Step 2: Outcome model with Mills ratio correction
    train_mask = ~target_missing
    X_corrected = np.column_stack([X_feat[train_mask], mills[train_mask]])
    y_train = df[target_col][train_mask].values
    X_pred = np.column_stack([X_feat[target_missing.values], mills[target_missing.values]])

    try:
        model = LinearRegression().fit(X_corrected, y_train)
        preds = model.predict(X_pred)
        df_result.loc[target_missing, target_col] = preds
        filled += int(target_missing.sum())
    except Exception:
        df_result.loc[target_missing, target_col] = df[target_col].mean()
        filled += int(target_missing.sum())

    metadata = {
        "target_column": target_col,
        "selection_model": "Logistic (Probit approx)",
        "total_filled": filled,
    }
    return df_result, metadata
