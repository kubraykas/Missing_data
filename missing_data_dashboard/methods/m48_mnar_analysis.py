import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LogisticRegression
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "48", "name": "MNAR Diagnostic Analysis", "name_tr": "MNAR Tanı Analizi",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MNAR",
    "description": "Pattern mixture ve seçim modeli yaklaşımlarının birleşimiyle MNAR belirtilerini inceler; delta duyarlılığı hesaplar.",
    "pros": ["MNAR mekanizmasını görselleştirir", "Duyarlılık analizi sağlar"],
    "cons": ["Tanı amaçlı; kesin tahmin değil"],
    "reference": "Molenberghs et al. (1998); Verbeke & Molenberghs (2000)",
    "complexity": "Yüksek", "mcar_ok": False, "mar_ok": True, "mnar_ok": True,
}
DEFAULT_PARAMS: Dict[str, Any] = {"delta": 0.5}


def get_params_ui() -> Dict[str, Any]:
    delta = st.slider("MNAR duyarlılık δ (σ birimiyle)", -3.0, 3.0, 0.5, 0.1)
    return {"delta": float(delta)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    delta = float(params.get("delta", 0.5))
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()

    if not num_cols:
        return df_result, {"total_filled": 0}

    diagnostics = {}
    for col in num_cols:
        missing_mask = df[col].isnull()
        if not missing_mask.any():
            continue
        mu_obs = df[col].mean()
        sigma_obs = df[col].std(ddof=1) + 1e-12

        # Pattern mixture estimate
        mu_mnar = mu_obs + delta * sigma_obs

        # Fill with MNAR-shifted mean
        df_result.loc[missing_mask, col] = mu_mnar

        # Log-odds of missingness related to self
        feature_cols = [c for c in num_cols if c != col]
        lor = {}
        if feature_cols:
            X = df[feature_cols].fillna(df[feature_cols].mean()).values
            y = missing_mask.astype(int).values
            if y.sum() >= 3 and (~missing_mask).sum() >= 3:
                try:
                    lr = LogisticRegression(max_iter=500, random_state=42)
                    lr.fit(X, y)
                    lor = {f: round(float(c), 4) for f, c in zip(feature_cols, lr.coef_[0])}
                except Exception:
                    pass

        diagnostics[col] = {
            "n_missing": int(missing_mask.sum()),
            "pct_missing": round(100 * missing_mask.mean(), 2),
            "mar_mean": round(mu_obs, 4),
            "mnar_shifted_mean": round(mu_mnar, 4),
            "log_odds_predictors": lor,
        }

    metadata = {
        "delta": delta,
        "diagnostics": diagnostics,
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
