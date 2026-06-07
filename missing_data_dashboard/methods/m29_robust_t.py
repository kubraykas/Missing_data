import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "29", "name": "Robust t-Distribution Models", "name_tr": "Sağlam t-Dağılımı Modelleri",
    "category": "Sağlamlık ve Ölçüm Modelleri", "assumption": "MAR",
    "description": "Normallik yerine çok değişkenli t-dağılımı varsayılır; aykırı değerlere sağlam ECME tahmini uygulanır.",
    "pros": ["Aykırı değerlere sağlam", "Normal modelin doğal genellemesi"],
    "cons": ["Serbestlik derecesi tahmini gerekir", "ECME implementasyonu karmaşık"],
    "reference": "Liu & Rubin (1995), Biometrika; Little (1988), J Am Stat Assoc",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"nu": 4.0, "max_iter": 100, "tol": 1e-4}


def get_params_ui() -> Dict[str, Any]:
    nu = st.slider("Serbestlik derecesi (ν)", 1.0, 30.0, 4.0, 0.5)
    max_iter = st.slider("max_iter", 20, 300, 100)
    tol = st.number_input("Yakınsama eşiği", value=1e-4, format="%.6f", step=1e-5)
    return {"nu": float(nu), "max_iter": max_iter, "tol": float(tol)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    nu = float(params.get("nu", 4.0))
    max_iter = int(params.get("max_iter", 100))
    tol = float(params.get("tol", 1e-4))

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

    for it in range(max_iter):
        mu = X_imp.mean(axis=0)
        Sigma = np.cov(X_imp.T, bias=False) + 1e-6 * np.eye(p)
        Sigma_inv = np.linalg.pinv(Sigma)

        # E-step: weights for t-distribution
        weights = np.ones(n)
        for i in range(n):
            d = X_imp[i] - mu
            maha = float(d @ Sigma_inv @ d)
            weights[i] = (nu + p) / (nu + maha)

        # M-step
        w_sum = weights.sum()
        mu_new = (weights[:, None] * X_imp).sum(axis=0) / w_sum
        diff = X_imp - mu_new
        Sigma_new = (weights[:, None] * diff).T @ diff / n + 1e-6 * np.eye(p)

        # I-step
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
                X_new[i, m_idx] = mu_new[m_idx]
                continue
            Smo = Sigma_new[np.ix_(m_idx, o_idx)]
            X_new[i, m_idx] = (mu_new[m_idx] +
                                Smo @ np.linalg.pinv(Sigma_new[np.ix_(o_idx, o_idx)]) @
                                (X[i, o_idx] - mu_new[o_idx]))

        if np.max(np.abs(mu_new - mu)) < tol:
            X_imp = X_new
            break
        X_imp = X_new

    df_result[num_cols] = X_imp
    metadata = {"nu": nu, "max_iter": max_iter,
                "total_filled": int(df[num_cols].isnull().sum().sum())}
    return df_result, metadata
