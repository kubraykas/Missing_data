import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "45", "name": "Censoring / Survival Models", "name_tr": "Sansürleme / Hayatta Kalma Modelleri",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MAR",
    "description": "Tobit/sansürleme modeliyle alt veya üst limitlerin altında/üstünde kalan (sansürlenmiş) gözlemler için truncated-normal beklenti değerleri hesaplanır.",
    "pros": ["Sansürlü veriyi doğru modeller", "Tobit ile uyumlu"],
    "cons": ["Sansür limitini bilmek gerekir"],
    "reference": "Tobin (1958), Econometrica; Berk (1983)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"censor_type": "left", "censor_limit": 0.0}


def get_params_ui() -> Dict[str, Any]:
    censor_type = st.selectbox("Sansür tipi", ["left", "right", "both"])
    censor_limit = st.number_input("Sansür limiti (alt/üst)", value=0.0, step=0.1)
    return {"censor_type": censor_type, "censor_limit": float(censor_limit)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    censor_type = params.get("censor_type", "left")
    censor_limit = float(params.get("censor_limit", 0.0))

    from scipy.stats import truncnorm
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    filled = 0

    for col in num_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        mu = df_result[col].mean()
        sigma = df_result[col].std(ddof=1) + 1e-12

        if censor_type == "left":
            a = (censor_limit - mu) / sigma
            b = np.inf
        elif censor_type == "right":
            a = -np.inf
            b = (censor_limit - mu) / sigma
        else:  # both
            a = (censor_limit - mu) / sigma
            b = -a  # symmetric

        # E[Y | Y censored] = truncated normal mean
        tn = truncnorm(a, b, loc=mu, scale=sigma)
        fill_val = float(tn.mean())
        df_result.loc[missing_mask, col] = fill_val
        filled += int(missing_mask.sum())

    metadata = {
        "censor_type": censor_type,
        "censor_limit": censor_limit,
        "total_filled": filled,
    }
    return df_result, metadata
