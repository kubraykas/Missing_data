import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "15", "name": "Multivariate Normal Model", "name_tr": "Çok Değişkenli Normal Model",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Veri çok değişkenli normal dağılım varsayımı altında modellenir; eksik değerler tam koşullu normal dağılımlardan örneklenir.",
    "pros": ["Teorik olarak köklü", "EM ile etkin parametre tahmini"],
    "cons": ["Normallik varsayımı kısıtlayıcı", "Kategorik değişken desteği sınırlı"],
    "reference": "Schafer (1997); Little & Rubin (2020)",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"n_draws": 1, "random_seed": 42}


def get_params_ui() -> Dict[str, Any]:
    n_draws = st.slider("Örneklem sayısı (ortalama alınır)", 1, 20, 1)
    random_seed = st.number_input("Rastgele tohum", value=42, step=1)
    return {"n_draws": n_draws, "random_seed": int(random_seed)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    n_draws = int(params.get("n_draws", 1))
    rng = np.random.default_rng(int(params.get("random_seed", 42)))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    X = df[num_cols].values.astype(float)
    n, p = X.shape

    # Estimate parameters via EM
    X_work = X.copy()
    for j in range(p):
        mask = np.isnan(X_work[:, j])
        X_work[mask, j] = np.nanmean(X[:, j])

    for _ in range(100):
        mu = X_work.mean(axis=0)
        Sigma = np.cov(X_work.T, bias=False) + 1e-6 * np.eye(p)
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
            Soo_inv = np.linalg.pinv(Sigma[np.ix_(o_idx, o_idx)])
            X_new[i, m_idx] = mu[m_idx] + Smo @ Soo_inv @ (X[i, o_idx] - mu[o_idx])
        if np.max(np.abs(X_new - X_work)) < 1e-4:
            X_work = X_new
            break
        X_work = X_new

    # Draw samples from conditional MVN
    accumulated = np.zeros_like(X_work)
    for _ in range(n_draws):
        X_sample = X_work.copy()
        for i in range(n):
            mis = np.isnan(X[i])
            if not mis.any():
                X_sample[i] = X[i]
                continue
            obs = ~mis
            o_idx = np.where(obs)[0]
            m_idx = np.where(mis)[0]
            mu_cond = X_work[i, m_idx]
            if len(o_idx) > 0:
                Smm_c = Sigma[np.ix_(m_idx, m_idx)] - \
                        Sigma[np.ix_(m_idx, o_idx)] @ \
                        np.linalg.pinv(Sigma[np.ix_(o_idx, o_idx)]) @ \
                        Sigma[np.ix_(o_idx, m_idx)] + 1e-6 * np.eye(len(m_idx))
            else:
                Smm_c = Sigma[np.ix_(m_idx, m_idx)] + 1e-6 * np.eye(len(m_idx))
            try:
                X_sample[i, m_idx] = rng.multivariate_normal(mu_cond, Smm_c)
            except Exception:
                X_sample[i, m_idx] = mu_cond
        accumulated += X_sample
    df_result[num_cols] = accumulated / n_draws

    metadata = {
        "n_draws": n_draws,
        "total_filled": int(df[num_cols].isnull().sum().sum()),
        "estimated_mu": {c: round(float(m), 4) for c, m in zip(num_cols, X_work.mean(axis=0))},
    }
    return df_result, metadata
