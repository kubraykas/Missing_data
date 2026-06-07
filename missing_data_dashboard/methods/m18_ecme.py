import pandas as pd
import numpy as np
import streamlit as st
from scipy.special import digamma, gammaln
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "18", "name": "ECME Algorithm", "name_tr": "ECME Algoritması",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "CM adımlarının bir kısmı gözlemlenen veri olabilirliğini maksimize eder. t-dağılımlı modelde etkindir.",
    "pros": ["ECM'den çok daha hızlı yakınsayabilir", "t-dağılımı için doğal"],
    "cons": ["ECM'den karmaşık", "Model özgü uygulama gerekir"],
    "reference": "Liu & Rubin (1994), Statistica Sinica",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_iter": 100, "nu": 5.0, "tol": 1e-4}


def get_params_ui() -> Dict[str, Any]:
    max_iter = st.slider("max_iter", 20, 300, 100)
    nu = st.slider("Serbestlik derecesi (ν)", 1.0, 30.0, 5.0, 0.5,
                   help="t-dağılımı için; ν→∞ normal dağılıma yaklaşır")
    tol = st.number_input("Yakınsama eşiği", value=1e-4, format="%.6f", step=1e-5)
    return {"max_iter": max_iter, "nu": float(nu), "tol": float(tol)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_iter = int(params.get("max_iter", 100))
    nu = float(params.get("nu", 5.0))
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
        mu = X_imp.mean(axis=0)
        Sigma = np.cov(X_imp.T, bias=False) + 1e-6 * np.eye(p)
        Sigma_inv = np.linalg.pinv(Sigma)

        # E-step for t-model: compute weights w_i = E[u_i | x_i, theta]
        weights = np.ones(n)
        for i in range(n):
            obs = ~np.isnan(X[i])
            o_idx = np.where(obs)[0]
            if len(o_idx) == 0:
                continue
            d = X_imp[i, o_idx] - mu[o_idx]
            Soo = Sigma[np.ix_(o_idx, o_idx)]
            maha = float(d @ np.linalg.pinv(Soo) @ d)
            weights[i] = (nu + len(o_idx)) / (nu + maha)

        # CM-step 1: update mu (weighted mean)
        w_sum = weights.sum()
        mu_new = (weights[:, None] * X_imp).sum(axis=0) / w_sum

        # CM-step 2: update Sigma
        diff = X_imp - mu_new
        Sigma_new = (weights[:, None] * diff).T @ diff / n + 1e-6 * np.eye(p)

        # I-step: impute missing values using updated params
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

        delta = float(np.max(np.abs(mu_new - mu)))
        X_imp = X_new
        iterations = it + 1
        if delta < tol:
            break

    df_result[num_cols] = X_imp
    metadata = {"max_iter": max_iter, "nu": nu, "iterations": iterations,
                "total_filled": int(df[num_cols].isnull().sum().sum())}
    return df_result, metadata
