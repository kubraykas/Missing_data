import pandas as pd
import numpy as np
import streamlit as st
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "10", "name": "FIML", "name_tr": "Tam Bilgi Maksimum Olabilirlik",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Her gözlem için mevcut değişkenlerin olabilirliği maksimize edilir. Kovaryans yapısı ve ortalamalar birlikte tahmin edilir.",
    "pros": ["Tüm gözlemleri kullanır", "Yansızsız ve etkin (MAR)", "Veri silmez"],
    "cons": ["Normallik gerektirir", "Büyük modellerde yavaş"],
    "reference": "Arbuckle (1996); Enders (2010), Applied Missing Data Analysis",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_iter": 200, "tol": 1e-4}


def get_params_ui() -> Dict[str, Any]:
    max_iter = st.slider("max_iter", 50, 500, 200)
    tol = st.number_input("Yakınsama eşiği (tol)", value=1e-4, format="%.6f", step=1e-5)
    return {"max_iter": max_iter, "tol": float(tol)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_iter = int(params.get("max_iter", 200))
    tol = float(params.get("tol", 1e-4))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    iterations = 0

    if num_cols:
        # FIML approximated via EM on MVN model (analytically equivalent for linear models)
        X = df[num_cols].values.astype(float)
        n, p = X.shape
        mu = np.nanmean(X, axis=0)
        Sigma = np.eye(p)

        X_imp = X.copy()
        for j in range(p):
            mask = np.isnan(X_imp[:, j])
            X_imp[mask, j] = mu[j]

        for it in range(max_iter):
            mu_old = mu.copy()
            # E-step: impute conditional means
            Sigma_reg = Sigma + 1e-6 * np.eye(p)
            for i in range(n):
                obs = ~np.isnan(X[i])
                mis = np.isnan(X[i])
                if not mis.any():
                    continue
                o_idx = np.where(obs)[0]
                m_idx = np.where(mis)[0]
                Smo = Sigma_reg[np.ix_(m_idx, o_idx)]
                Soo = Sigma_reg[np.ix_(o_idx, o_idx)]
                Soo_inv = np.linalg.pinv(Soo)
                X_imp[i, m_idx] = mu[m_idx] + Smo @ Soo_inv @ (X[i, o_idx] - mu[o_idx])
            # M-step
            mu = X_imp.mean(axis=0)
            Sigma = np.cov(X_imp.T, bias=False) + 1e-6 * np.eye(p)
            iterations = it + 1
            if np.max(np.abs(mu - mu_old)) < tol:
                break

        df_result[num_cols] = X_imp

    metadata = {
        "method": "FIML (MVN EM approximation)",
        "iterations": iterations,
        "total_filled": int(df[num_cols].isnull().sum().sum()) if num_cols else 0,
    }
    return df_result, metadata
