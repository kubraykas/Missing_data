import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "41", "name": "Raking / Iterative Proportional Fitting", "name_tr": "Raking / Yinelemeli Orantılı Uydurma",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MCAR",
    "description": "IPF (Deming-Stephan) algoritması ile gözlemlenen marjinaller nüfus hedef marjinallerine iteratif olarak kalibre edilir.",
    "pros": ["Çok değişkenli marjin hedefleri", "Sürveyde standart"],
    "cons": ["Nüfus marjini gerekir", "Aşırı uç ağırlıklar olabilir"],
    "reference": "Deming & Stephan (1940), Ann Math Stat",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_iter": 50, "tol": 1e-5}


def get_params_ui() -> Dict[str, Any]:
    max_iter = st.slider("IPF iterasyon sayısı", 5, 200, 50)
    tol = st.number_input("Yakınsama eşiği", value=1e-5, format="%.8f", step=1e-6)
    return {"max_iter": max_iter, "tol": float(tol)}


def _ipf_1d(weights: np.ndarray, groups: np.ndarray, target_sum: float) -> np.ndarray:
    """Single IPF cycle: scale weights so group sums match target_sum."""
    for g in np.unique(groups):
        mask = groups == g
        current = weights[mask].sum()
        if current > 0:
            weights[mask] *= target_sum / current / len(np.unique(groups))
    return weights


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_iter = int(params.get("max_iter", 50))
    tol = float(params.get("tol", 1e-5))

    df_result = df.copy()
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    filled = 0

    # Fill missing with weighted (raked) column means
    if not num_cols:
        return df_result, {"total_filled": 0}

    n = len(df_result)
    weights = np.ones(n)

    # Use quartile groups for raking on first available complete numeric col
    complete_col = None
    for c in num_cols:
        if df[c].notnull().all():
            complete_col = c
            break

    if complete_col:
        ref = df[complete_col].values
        groups = pd.qcut(ref, q=min(4, n // 2), labels=False, duplicates="drop").astype(int) if n > 8 else np.zeros(n, dtype=int)
        target_sum = n / max(len(np.unique(groups)), 1)
        for _ in range(max_iter):
            weights_prev = weights.copy()
            weights = _ipf_1d(weights, groups, target_sum)
            if np.max(np.abs(weights - weights_prev)) < tol:
                break

    for col in num_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        obs = df_result[col][~missing_mask].values
        w_obs = weights[~missing_mask.values]
        if w_obs.sum() > 0:
            raked_mean = np.average(obs, weights=w_obs)
        else:
            raked_mean = np.nanmean(df_result[col].values)
        df_result.loc[missing_mask, col] = raked_mean
        filled += int(missing_mask.sum())

    metadata = {"max_iter": max_iter, "tol": tol, "total_filled": filled,
                "raking_col": complete_col}
    return df_result, metadata
