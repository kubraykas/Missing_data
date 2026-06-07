import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "19", "name": "PX-EM Algorithm", "name_tr": "PX-EM Algoritması",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Parametre Genişletme EM — genişletilmiş parametre uzayında EM uygular, ardından orijinal parametrelere indirger. Standart EM'den hızlı yakınsar.",
    "pros": ["EM'den hızlı yakınsama", "Kolay uygulanabilir"],
    "cons": ["Genişletme seçimi uzmanlık ister"],
    "reference": "Liu, Rubin & Wu (1998), Biometrika",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_iter": 100, "tol": 1e-4, "alpha": 1.1}


def get_params_ui() -> Dict[str, Any]:
    max_iter = st.slider("max_iter", 20, 300, 100)
    tol = st.number_input("Yakınsama eşiği", value=1e-4, format="%.6f", step=1e-5)
    alpha = st.slider("Genişletme faktörü (α)", 1.01, 2.0, 1.1, 0.01,
                      help="Sigma'yı α ile ölçekleyerek hızlandırma sağlar")
    return {"max_iter": max_iter, "tol": float(tol), "alpha": float(alpha)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_iter = int(params.get("max_iter", 100))
    tol = float(params.get("tol", 1e-4))
    alpha = float(params.get("alpha", 1.1))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    X = df[num_cols].values.astype(float)
    n, p = X.shape

    X_imp = X.copy()
    for j in range(p):
        m = np.isnan(X_imp[:, j])
        X_imp[m, j] = np.nanmean(X[:, j])

    iterations = 0
    for it in range(max_iter):
        mu_old = X_imp.mean(axis=0)
        # PX-E step: use expanded Sigma = alpha * Sigma
        Sigma = np.cov(X_imp.T, bias=False) + 1e-6 * np.eye(p)
        Sigma_expanded = alpha * Sigma

        X_new = X.copy()
        for i in range(n):
            mis = np.isnan(X[i])
            obs = ~mis
            if not mis.any():
                X_new[i] = X[i]
                continue
            o_idx = np.where(obs)[0]
            m_idx = np.where(mis)[0]
            if len(o_idx) == 0:
                X_new[i, m_idx] = mu_old[m_idx]
                continue
            Smo = Sigma_expanded[np.ix_(m_idx, o_idx)]
            Soo_inv = np.linalg.pinv(Sigma_expanded[np.ix_(o_idx, o_idx)])
            X_new[i, m_idx] = mu_old[m_idx] + Smo @ Soo_inv @ (X[i, o_idx] - mu_old[o_idx])

        # PX-M step: update mu (projection back to original space)
        mu_new = X_new.mean(axis=0)
        delta = float(np.max(np.abs(mu_new - mu_old)))
        X_imp = X_new
        iterations = it + 1
        if delta < tol:
            break

    df_result[num_cols] = X_imp
    metadata = {"max_iter": max_iter, "tol": tol, "alpha": alpha, "iterations": iterations,
                "total_filled": int(df[num_cols].isnull().sum().sum())}
    return df_result, metadata
