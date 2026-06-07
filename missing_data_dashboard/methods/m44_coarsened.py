import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "44", "name": "Coarsened / Interval Data Imputation", "name_tr": "Kaba/Aralıklı Veri Ataması",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MAR",
    "description": "Değerler tam bilinmeyip bir aralık içinde bilindiğinde EM ile aralık ortası veya truncated normal çekimi kullanılarak değer atanır.",
    "pros": ["Ölçüm belirsizliğini modeller", "Gürültülü veri için uygun"],
    "cons": ["Aralık bilgisi gerektirir"],
    "reference": "Heitjan & Rubin (1991), Ann Stat; Manski (2003)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"method": "midpoint", "interval_width": 1.0}


def get_params_ui() -> Dict[str, Any]:
    method = st.selectbox(
        "Atama yöntemi",
        ["midpoint", "truncated_normal", "uniform"],
        format_func=lambda x: {
            "midpoint": "Aralık ortası",
            "truncated_normal": "Truncated normal çekimi",
            "uniform": "Uniform çekim",
        }[x],
    )
    interval_width = st.number_input("Aralık genişliği (σ cinsinden)", value=1.0, min_value=0.01, step=0.1)
    return {"method": method, "interval_width": float(interval_width)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    method = params.get("method", "midpoint")
    interval_width = float(params.get("interval_width", 1.0))
    rng = np.random.default_rng(42)

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    filled = 0

    for col in num_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        mu = df_result[col].mean()
        sigma = df_result[col].std(ddof=1) + 1e-12
        n_miss = int(missing_mask.sum())

        if method == "midpoint":
            fill = mu
        elif method == "uniform":
            lo = mu - interval_width * sigma / 2
            hi = mu + interval_width * sigma / 2
            fill = rng.uniform(lo, hi, size=n_miss)
        else:  # truncated_normal
            from scipy.stats import truncnorm
            lo = mu - interval_width * sigma / 2
            hi = mu + interval_width * sigma / 2
            a, b = (lo - mu) / sigma, (hi - mu) / sigma
            fill = truncnorm.rvs(a, b, loc=mu, scale=sigma, size=n_miss, random_state=42)

        df_result.loc[missing_mask, col] = fill if np.ndim(fill) > 0 else [fill] * n_miss
        filled += n_miss

    metadata = {"method": method, "interval_width": interval_width, "total_filled": filled}
    return df_result, metadata
