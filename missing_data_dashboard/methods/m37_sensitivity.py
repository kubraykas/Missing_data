import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "37", "name": "Sensitivity Analysis (Tipping Point)", "name_tr": "Duyarlılık Analizi (Tipping Point)",
    "category": "MNAR ve Duyarlılık", "assumption": "MNAR",
    "description": "MAR sonuçlarının farklı MNAR sapmaları altında ne kadar değiştiğini gösteren tipping-point ve delta-shift analizleri yapılır.",
    "pros": ["Sonuçların sağlamlığını ölçer", "Basit yorumlanabilir delta"],
    "cons": ["Kesin tahminden ziyade aralık analizi"],
    "reference": "Tipping Point: Yan et al. (2009); Delta adjustment: Rubin (1977)",
    "complexity": "Orta", "mcar_ok": False, "mar_ok": True, "mnar_ok": True,
}
DEFAULT_PARAMS: Dict[str, Any] = {"delta_range": 2.0, "n_steps": 5}


def get_params_ui() -> Dict[str, Any]:
    delta_range = st.slider("Maksimum delta (σ)", 0.5, 5.0, 2.0, 0.5)
    n_steps = st.slider("Adım sayısı", 3, 20, 5)
    return {"delta_range": float(delta_range), "n_steps": int(n_steps)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    delta_range = float(params.get("delta_range", 2.0))
    n_steps = int(params.get("n_steps", 5))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    filled = 0

    if not num_cols:
        return df_result, {"total_filled": 0}

    sensitivity_table = {}
    deltas = np.linspace(-delta_range, delta_range, n_steps)

    for col in num_cols:
        missing_mask = df[col].isnull()
        if not missing_mask.any():
            continue
        col_mean = df[col].mean()
        col_std = df[col].std(ddof=1)

        # At delta=0 (MAR), fill with mean
        df_result.loc[missing_mask, col] = col_mean
        filled += int(missing_mask.sum())

        # Sensitivity: show what would happen for each delta
        row = {}
        for d in deltas:
            imputed_mean = col_mean + d * col_std
            row[f"δ={d:.1f}σ"] = round(imputed_mean, 4)
        sensitivity_table[col] = row

    metadata = {
        "delta_range": delta_range,
        "n_steps": n_steps,
        "sensitivity_table": sensitivity_table,
        "total_filled": filled,
    }
    return df_result, metadata
