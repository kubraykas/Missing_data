import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "17", "name": "ECM Algorithm", "name_tr": "ECM Algoritması",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Beklenti Koşullu Maksimizasyon — M adımı koşullu maksimizasyon alt adımlarına bölünür. Monoton yakınsama garantisi vardır.",
    "pros": ["M adımı daha basit", "Monoton yakınsama garantisi"],
    "cons": ["Standart EM'den daha yavaş", "Karmaşık modellerde uygulama zorluğu"],
    "reference": "Meng & Rubin (1993), Biometrika",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_iter": 100, "tol": 1e-4}


def get_params_ui() -> Dict[str, Any]:
    max_iter = st.slider("max_iter", 20, 300, 100)
    tol = st.number_input("Yakınsama eşiği", value=1e-4, format="%.6f", step=1e-5)
    return {"max_iter": max_iter, "tol": float(tol)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_iter = int(params.get("max_iter", 100))
    tol = float(params.get("tol", 1e-4))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    X = df[num_cols].values.astype(float)
    n, p = X.shape

    # Initialise
    X_imp = X.copy()
    for j in range(p):
        m = np.isnan(X_imp[:, j])
        X_imp[m, j] = np.nanmean(X[:, j])

    iterations = 0
    for it in range(max_iter):
        # E-step
        mu = X_imp.mean(axis=0)
        Sigma = np.cov(X_imp.T, bias=False) + 1e-6 * np.eye(p)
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
                X_new[i, m_idx] = mu[m_idx]
                continue
            Smo = Sigma[np.ix_(m_idx, o_idx)]
            X_new[i, m_idx] = mu[m_idx] + Smo @ np.linalg.pinv(Sigma[np.ix_(o_idx, o_idx)]) @ (X[i, o_idx] - mu[o_idx])

        # CM-steps: update mu, then Sigma separately
        mu_new = X_new.mean(axis=0)
        diff = float(np.max(np.abs(mu_new - mu)))
        X_imp = X_new
        iterations = it + 1
        if diff < tol:
            break

    df_result[num_cols] = X_imp
    metadata = {"max_iter": max_iter, "tol": tol, "iterations": iterations,
                "total_filled": int(df[num_cols].isnull().sum().sum())}
    return df_result, metadata
