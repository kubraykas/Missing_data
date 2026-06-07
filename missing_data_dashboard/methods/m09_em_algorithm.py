import pandas as pd
import numpy as np
import streamlit as st
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge
from typing import Dict, Any, Tuple, List

METHOD_INFO = {
    "id": "09", "name": "EM Algorithm", "name_tr": "EM Algoritması",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "E adımında eksik verilerin beklenen değerleri hesaplanır, M adımında model parametreleri maksimize edilir. Her iterasyondaki değişim izlenir.",
    "pros": ["Log-likelihood garanti artar", "MAR altında tutarlı"],
    "cons": ["Yerel optimuma takılabilir", "Standart hata ek adım gerektirir"],
    "reference": "Dempster, Laird & Rubin (1977), J R Stat Soc B",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_iter": 100, "tol": 1e-3}


def get_params_ui() -> Dict[str, Any]:
    max_iter = st.slider("max_iter", 10, 200, 100)
    tol = st.number_input("Yakınsama eşiği (tol)", value=1e-3, format="%.5f", step=1e-4)
    return {"max_iter": max_iter, "tol": float(tol)}


def _mvn_em(X: np.ndarray, max_iter: int, tol: float) -> Tuple[np.ndarray, List[float]]:
    """EM for multivariate normal model — returns imputed array and log-likelihood trace."""
    n, p = X.shape
    # Initialise with column means
    X_imp = X.copy()
    col_means = np.nanmean(X, axis=0)
    for j in range(p):
        mask = np.isnan(X_imp[:, j])
        X_imp[mask, j] = col_means[j]

    ll_trace: List[float] = []

    for iteration in range(max_iter):
        mu = X_imp.mean(axis=0)
        Sigma = np.cov(X_imp.T, bias=False) + 1e-6 * np.eye(p)
        Sigma_inv = np.linalg.pinv(Sigma)

        X_new = X_imp.copy()
        for i in range(n):
            obs_mask = ~np.isnan(X[i])
            mis_mask = np.isnan(X[i])
            if not mis_mask.any():
                continue
            o_idx = np.where(obs_mask)[0]
            m_idx = np.where(mis_mask)[0]
            Sigma_mo = Sigma[np.ix_(m_idx, o_idx)]
            Sigma_oo = Sigma[np.ix_(o_idx, o_idx)]
            try:
                Sigma_oo_inv = np.linalg.pinv(Sigma_oo)
            except Exception:
                continue
            x_o = X[i, o_idx] - mu[o_idx]
            cond_mean = mu[m_idx] + Sigma_mo @ Sigma_oo_inv @ x_o
            X_new[i, m_idx] = cond_mean

        # Approximate log-likelihood (Gaussian)
        mu_new = X_new.mean(axis=0)
        S_new = np.cov(X_new.T, bias=False) + 1e-6 * np.eye(p)
        sign, logdet = np.linalg.slogdet(S_new)
        ll = -0.5 * n * (p * np.log(2 * np.pi) + (sign * logdet))
        ll_trace.append(float(ll))

        delta = float(np.max(np.abs(X_new - X_imp)))
        X_imp = X_new
        if delta < tol:
            break

    return X_imp, ll_trace


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_iter = int(params.get("max_iter", 100))
    tol = float(params.get("tol", 1e-3))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    ll_trace: List[float] = []

    if num_cols:
        X = df[num_cols].values.copy().astype(float)
        X_imp, ll_trace = _mvn_em(X, max_iter, tol)
        df_result[num_cols] = X_imp

    metadata = {
        "max_iter": max_iter,
        "tol": tol,
        "converged_at": len(ll_trace),
        "final_ll": round(ll_trace[-1], 4) if ll_trace else None,
        "total_filled": int(df[num_cols].isnull().sum().sum()) if num_cols else 0,
        "ll_trace": ll_trace,  # stored for optional plotting
    }
    return df_result, metadata
