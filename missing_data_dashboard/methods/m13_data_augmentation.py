import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "13", "name": "Data Augmentation", "name_tr": "Veri Büyütme",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Tanner & Wong (1987) veri büyütme: I-adımı (eksik veri örnekleme) ve P-adımı (parametre örnekleme) döngüsü.",
    "pros": ["Bayesian çıkarım için güçlü", "MVN için tam çözüm"],
    "cons": ["Yavaş", "Büyük parametre uzayında zorlanır"],
    "reference": "Tanner & Wong (1987), J Am Stat Assoc",
    "complexity": "Çok Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"n_cycles": 500, "burn_in": 100, "random_seed": 42}


def get_params_ui() -> Dict[str, Any]:
    n_cycles = st.slider("I-P döngüsü sayısı", 50, 2000, 500, 50)
    burn_in = st.slider("Burn-in", 50, 500, 100, 50)
    random_seed = st.number_input("Rastgele tohum", value=42, step=1)
    return {"n_cycles": n_cycles, "burn_in": burn_in, "random_seed": int(random_seed)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    n_cycles = int(params.get("n_cycles", 500))
    burn_in = int(params.get("burn_in", 100))
    rng = np.random.default_rng(int(params.get("random_seed", 42)))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    X = df[num_cols].values.astype(float)
    n, p = X.shape

    # Initialise
    X_cur = X.copy()
    for j in range(p):
        mask = np.isnan(X_cur[:, j])
        X_cur[mask, j] = np.nanmean(X[:, j])

    samples = []
    for cycle in range(n_cycles):
        # P-step: sample parameters from Wishart/Normal
        mu_cur = X_cur.mean(axis=0)
        S_cur = np.cov(X_cur.T, bias=False) + 1e-4 * np.eye(p)
        # Sample Sigma from inverse-Wishart (approximated)
        scale = n * S_cur
        df_wish = n + p + 1
        try:
            L = np.linalg.cholesky(np.linalg.pinv(scale / df_wish))
            W = (L @ rng.standard_normal((p, df_wish))).T
            Sigma_samp = np.linalg.pinv(W.T @ W)
        except Exception:
            Sigma_samp = S_cur
        # Sample mu from Normal
        mu_samp = rng.multivariate_normal(mu_cur, Sigma_samp / n)

        # I-step: impute missing from p(X_mis | X_obs, mu, Sigma)
        for i in range(n):
            mis = np.isnan(X[i])
            obs = ~mis
            if not mis.any():
                continue
            o_idx = np.where(obs)[0]
            m_idx = np.where(mis)[0]
            Smo = Sigma_samp[np.ix_(m_idx, o_idx)]
            Soo = Sigma_samp[np.ix_(o_idx, o_idx)]
            Smm = Sigma_samp[np.ix_(m_idx, m_idx)]
            Soo_inv = np.linalg.pinv(Soo)
            mu_cond = mu_samp[m_idx] + Smo @ Soo_inv @ (X[i, o_idx] - mu_samp[o_idx])
            Sigma_cond = Smm - Smo @ Soo_inv @ Smo.T + 1e-6 * np.eye(len(m_idx))
            try:
                X_cur[i, m_idx] = rng.multivariate_normal(mu_cond, Sigma_cond)
            except Exception:
                X_cur[i, m_idx] = mu_cond

        if cycle >= burn_in:
            samples.append(X_cur.copy())

    X_post = np.stack(samples, axis=0).mean(axis=0) if samples else X_cur
    df_result[num_cols] = X_post

    metadata = {
        "n_cycles": n_cycles, "burn_in": burn_in,
        "effective_samples": len(samples),
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
