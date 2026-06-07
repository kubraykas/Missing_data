import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LogisticRegression
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "39", "name": "Inverse Probability Weighting (IPW)", "name_tr": "Ters Olasılık Ağırlıklandırma (IPW)",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MAR",
    "description": "Eksik değere sahip bireyler için gözlenme olasılığı logistik regresyon ile tahmin edilir; tam gözlemler bu ağırlıklarla ağırlıklandırılır (IPTW).",
    "pros": ["MAR için tutarlı tahmin", "Sonuç modeline müdahale gerektirmez"],
    "cons": ["Aşırı uç ağırlıklar kararsız olabilir"],
    "reference": "Robins, Rotnitzky & Zhao (1994), J Am Stat Assoc",
    "complexity": "Orta", "mcar_ok": False, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"target_col": "", "stabilize": True, "trim_quantile": 0.99}


def get_params_ui() -> Dict[str, Any]:
    target_col = st.text_input("Hedef sütun (boş → ilk sayısal sütun)", value="")
    stabilize = st.checkbox("Stabilize weights", value=True)
    trim_quantile = st.slider("Ağırlık kırpma yüzdesi", 0.90, 1.0, 0.99, 0.01)
    return {
        "target_col": target_col.strip(),
        "stabilize": stabilize,
        "trim_quantile": float(trim_quantile),
    }


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    target_col = params.get("target_col", "").strip()
    stabilize = bool(params.get("stabilize", True))
    trim_quantile = float(params.get("trim_quantile", 0.99))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()

    if not num_cols:
        return df_result, {"total_filled": 0}
    if not target_col or target_col not in num_cols:
        target_col = num_cols[0]

    # Feature columns
    feature_cols = [c for c in num_cols if c != target_col]
    filled = 0

    # Fill feature columns with mean for model fitting
    for col in feature_cols:
        mask = df_result[col].isnull()
        if mask.any():
            df_result.loc[mask, col] = df_result[col].mean()
            filled += int(mask.sum())

    target_missing = df[target_col].isnull()
    R = (~target_missing).astype(int)  # R=1 if observed

    if not target_missing.any():
        return df_result, {"total_filled": filled}

    if not feature_cols:
        df_result.loc[target_missing, target_col] = df[target_col].mean()
        filled += int(target_missing.sum())
        return df_result, {"total_filled": filled, "note": "No features for IPW"}

    X_feat = df_result[feature_cols].values

    try:
        # Step 1: Fit propensity score model P(R=1 | X)
        lr = LogisticRegression(max_iter=1000, random_state=42)
        lr.fit(X_feat, R.values)
        p_obs = lr.predict_proba(X_feat)[:, 1]
        p_obs = np.clip(p_obs, 1e-6, 1 - 1e-6)

        if stabilize:
            p_marginal = R.mean()
            weights = np.where(R.values == 1, p_marginal / p_obs, 0.0)
        else:
            weights = np.where(R.values == 1, 1.0 / p_obs, 0.0)

        # Trim extreme weights
        cap = np.quantile(weights[weights > 0], trim_quantile)
        weights = np.clip(weights, 0, cap)

        # Step 2: Weighted mean for imputation
        obs_vals = df[target_col][~target_missing].values
        obs_weights = weights[~target_missing.values]
        if obs_weights.sum() > 0:
            ipw_mean = np.average(obs_vals, weights=obs_weights)
        else:
            ipw_mean = df[target_col].mean()

        df_result.loc[target_missing, target_col] = ipw_mean
        filled += int(target_missing.sum())

        weight_summary = {
            "min": float(weights[weights > 0].min()),
            "max": float(weights[weights > 0].max()),
            "mean": float(weights[weights > 0].mean()),
            "ipw_mean": float(ipw_mean),
        }
    except Exception:
        df_result.loc[target_missing, target_col] = df[target_col].mean()
        filled += int(target_missing.sum())
        weight_summary = {}

    metadata = {
        "target_column": target_col,
        "stabilize": stabilize,
        "trim_quantile": trim_quantile,
        "weight_summary": weight_summary,
        "total_filled": filled,
    }
    return df_result, metadata
