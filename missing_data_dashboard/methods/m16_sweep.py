import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "16", "name": "Sweep Operator Methods", "name_tr": "Süpürme Operatörü Yöntemleri",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Sweep operatörü kovaryans matrisini işleyerek her eksiklik örüntüsü için koşullu ortalama ve varyanssı verimli hesaplar.",
    "pros": ["Hesaplama açısından verimli", "Matris inversiyonunun alternatifi"],
    "cons": ["Sayısal kararsızlık riski", "Doğrusal modellere özgü"],
    "reference": "Beaton (1964); Little & Rubin (2020)",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {}


def get_params_ui() -> Dict[str, Any]:
    st.write("Sweep operatörü parametrik ayar gerektirmez.")
    return {}


def _sweep(A: np.ndarray, k: int) -> np.ndarray:
    """Sweep matrix A on pivot k (in-place)."""
    A = A.copy()
    p = A.shape[0]
    pivot = A[k, k]
    if abs(pivot) < 1e-12:
        return A
    A[k, :] /= pivot
    for i in range(p):
        if i != k:
            factor = A[i, k]
            A[i, :] -= factor * A[k, :]
            A[i, k] = -factor / pivot
    A[k, k] = 1.0 / pivot
    return A


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    X = df[num_cols].values.astype(float)
    n, p = X.shape

    # Estimate augmented mean/covariance from available cases
    mu = np.nanmean(X, axis=0)
    X_c = X.copy()
    for j in range(p):
        m = np.isnan(X_c[:, j])
        X_c[m, j] = mu[j]
    Sigma = np.cov(X_c.T, bias=False) + 1e-6 * np.eye(p)

    # Build augmented matrix [Sigma + mu mu^T, mu; mu^T, 1]
    aug = np.zeros((p + 1, p + 1))
    aug[:p, :p] = Sigma + np.outer(mu, mu)
    aug[:p, p] = mu
    aug[p, :p] = mu
    aug[p, p] = 1.0

    # Sweep all observed-variable positions to get regression coefficients
    filled = 0
    X_imp = X.copy()
    for i in range(n):
        mis = np.isnan(X[i])
        if not mis.any():
            continue
        obs = ~mis
        o_idx = list(np.where(obs)[0])
        m_idx = list(np.where(mis)[0])
        # Sweep on observed variable indices in augmented matrix
        A = aug.copy()
        for k in o_idx:
            A = _sweep(A, k)
        for j in m_idx:
            coef = A[j, o_idx]
            intercept = A[j, p]
            X_imp[i, j] = float(intercept + coef @ X[i, o_idx])
        filled += len(m_idx)

    df_result[num_cols] = X_imp
    metadata = {"total_filled": filled}
    return df_result, metadata
