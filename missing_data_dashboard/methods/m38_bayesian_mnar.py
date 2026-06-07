import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "38", "name": "Bayesian MNAR Models", "name_tr": "Bayesian MNAR Modelleri",
    "category": "MNAR ve Duyarlılık", "assumption": "MNAR",
    "description": "MNAR mekanizması için eksiklik ve veri süreci üzerine ayrı prior'lar tanımlanır. PyMC varsa kullanılır, yoksa MCMC ile Numpy/Scipy uygulaması çalışır.",
    "pros": ["Belirsizlik doğru yansıtılır", "MNAR için teorik çerçeve"],
    "cons": ["Yavaş", "Tanımlama için güçlü prior gerekir"],
    "reference": "Little & Rubin (2020); Scharfstein et al. (1999)",
    "complexity": "Çok Yüksek", "mcar_ok": False, "mar_ok": False, "mnar_ok": True,
}
DEFAULT_PARAMS: Dict[str, Any] = {"n_samples": 200, "mnar_shift": 0.5}


def get_params_ui() -> Dict[str, Any]:
    n_samples = st.slider("MCMC örneklem sayısı", 100, 1000, 200)
    mnar_shift = st.slider("MNAR kayma (δ, σ birimiyle)", -3.0, 3.0, 0.5, 0.1)
    return {"n_samples": n_samples, "mnar_shift": float(mnar_shift)}


def _numpy_bayesian_impute(df_num: pd.DataFrame, n_samples: int, mnar_shift: float) -> np.ndarray:
    """Numpy/Scipy fallback: Metropolis-Hastings with MNAR shift."""
    rng = np.random.default_rng(42)
    X = df_num.values.astype(float)
    n, p = X.shape
    X_imp = X.copy()
    for j in range(p):
        m = np.isnan(X_imp[:, j])
        X_imp[m, j] = np.nanmean(X[:, j])

    mu = X_imp.mean(axis=0)
    Sigma = np.cov(X_imp.T, bias=False) + 1e-6 * np.eye(p)
    samples = [X_imp.copy()]

    for _ in range(n_samples):
        mu_prop = rng.multivariate_normal(mu, Sigma / n)
        X_new = X_imp.copy()
        for i in range(n):
            mis = np.isnan(X[i])
            if not mis.any():
                continue
            obs = ~mis
            m_idx = np.where(mis)[0]
            o_idx = np.where(obs)[0]
            Smm = Sigma[np.ix_(m_idx, m_idx)]
            Smo = Sigma[np.ix_(m_idx, o_idx)]
            Soo_inv = np.linalg.pinv(Sigma[np.ix_(o_idx, o_idx)])
            cond_mean = mu_prop[m_idx] + Smo @ Soo_inv @ (X[i, o_idx] - mu_prop[o_idx])
            cond_cov = Smm - Smo @ Soo_inv @ Smo.T + 1e-8 * np.eye(len(m_idx))
            # Apply MNAR shift
            cond_mean += mnar_shift * np.sqrt(np.diag(cond_cov))
            X_new[i, m_idx] = rng.multivariate_normal(cond_mean, cond_cov)
        mu = X_new.mean(axis=0)
        Sigma = np.cov(X_new.T, bias=False) + 1e-6 * np.eye(p)
        X_imp = X_new
        samples.append(X_new.copy())

    # Posterior mean
    return np.mean(samples[len(samples) // 2:], axis=0)


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    n_samples = int(params.get("n_samples", 200))
    mnar_shift = float(params.get("mnar_shift", 0.5))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    total_missing = int(df[num_cols].isnull().sum().sum())
    backend = "numpy_mcmc"

    try:
        import pymc as pm
        import pytensor.tensor as pt
        df_num = df[num_cols].copy()
        X_obs = df_num.dropna()
        if len(X_obs) < 3 or len(num_cols) < 1:
            raise ValueError("Not enough data for PyMC")
        with pm.Model() as model:
            mu_prior = pm.Normal("mu", mu=0, sigma=10, shape=len(num_cols))
            sigma_prior = pm.HalfNormal("sigma", sigma=5, shape=len(num_cols))
            obs = pm.Normal("obs", mu=mu_prior, sigma=sigma_prior, observed=X_obs.values)
            trace = pm.sample(n_samples, tune=200, progressbar=False, target_accept=0.9)
            mu_post = trace.posterior["mu"].values.reshape(-1, len(num_cols)).mean(axis=0)
            sigma_post = trace.posterior["sigma"].values.reshape(-1, len(num_cols)).mean(axis=0)
        rng = np.random.default_rng(42)
        for j, col in enumerate(num_cols):
            mask = df[col].isnull()
            if mask.any():
                draw_mean = mu_post[j] + mnar_shift * sigma_post[j]
                df_result.loc[mask, col] = rng.normal(draw_mean, sigma_post[j], size=int(mask.sum()))
        backend = "pymc"
    except Exception:
        X_imp = _numpy_bayesian_impute(df[num_cols], n_samples, mnar_shift)
        df_result[num_cols] = X_imp
        backend = "numpy_mcmc"

    metadata = {
        "backend": backend, "n_samples": n_samples,
        "mnar_shift": mnar_shift, "total_filled": total_missing,
    }
    return df_result, metadata
