import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "30", "name": "Adaptive Robust Estimation", "name_tr": "Uyarlanabilir Sağlam Tahmin",
    "category": "Sağlamlık ve Ölçüm Modelleri", "assumption": "MAR",
    "description": "Huber M-tahmincisi veya medyan/MAD tabanlı uyarlanabilir yöntemlerle aykırı değerlerden etkilenmeyen doldurmalar yapılır.",
    "pros": ["Aykırı değere çok sağlam", "Dağılım varsayımı gevşek"],
    "cons": ["Verimlilik kaybı olabilir"],
    "reference": "Huber (1981), Robust Statistics; Hampel et al. (1986)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"estimator": "huber", "k": 1.35}


def get_params_ui() -> Dict[str, Any]:
    estimator = st.selectbox("Sağlam tahminleyici",
                             ["huber", "median_mad", "trimmed_mean", "winsorized"])
    k = st.slider("Huber k parametresi", 0.5, 3.0, 1.35, 0.05,
                  help="Huber için k=1.35 yüksek verimlilik")
    trim_pct = st.slider("Kırpma yüzdesi (trimmed/winsorized)", 0.01, 0.25, 0.05, 0.01)
    return {"estimator": estimator, "k": float(k), "trim_pct": float(trim_pct)}


def _huber_location(x: np.ndarray, k: float, max_iter: int = 50) -> float:
    """Iterative Huber M-estimate of location."""
    mu = np.median(x)
    sigma = np.median(np.abs(x - mu)) / 0.6745 + 1e-12
    for _ in range(max_iter):
        u = (x - mu) / sigma
        w = np.where(np.abs(u) <= k, 1.0, k / (np.abs(u) + 1e-12))
        mu_new = np.sum(w * x) / np.sum(w)
        if abs(mu_new - mu) < 1e-6:
            break
        mu = mu_new
    return mu


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    estimator = params.get("estimator", "huber")
    k = float(params.get("k", 1.35))
    trim_pct = float(params.get("trim_pct", 0.05))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    filled = 0

    for col in num_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        available = df_result[col].dropna().values
        if len(available) == 0:
            continue

        if estimator == "huber":
            fill_val = _huber_location(available, k)
        elif estimator == "median_mad":
            fill_val = float(np.median(available))
        elif estimator == "trimmed_mean":
            n_trim = max(1, int(len(available) * trim_pct))
            sorted_vals = np.sort(available)
            fill_val = float(sorted_vals[n_trim:-n_trim].mean()) if n_trim < len(available) // 2 else float(np.median(available))
        else:  # winsorized
            from scipy.stats import mstats
            fill_val = float(mstats.winsorize(available, limits=[trim_pct, trim_pct]).mean())

        df_result.loc[missing_mask, col] = fill_val
        filled += int(missing_mask.sum())

    metadata = {"estimator": estimator, "k": k, "total_filled": filled}
    return df_result, metadata
