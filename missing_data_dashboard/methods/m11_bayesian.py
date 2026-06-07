import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "11", "name": "Bayesian Missing Data Model", "name_tr": "Bayesian Eksik Veri Modeli",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Eksik veriler gizli değişkenler olarak modellenir; önsel dağılım atanır, ardıl dağılım MCMC (PyMC) ile örneklenir.",
    "pros": ["Tam belirsizlik ölçümü", "Önsel bilgi entegrasyonu", "Esnek yapı"],
    "cons": ["Çok yavaş (MCMC)", "Önsel seçim hassasiyeti", "Yakınsama kontrolü gerekir"],
    "reference": "Gelman et al. (2013), Bayesian Data Analysis",
    "complexity": "Çok Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": True,
}
DEFAULT_PARAMS: Dict[str, Any] = {"n_draws": 500, "n_tune": 500, "chains": 1, "target_accept": 0.9}


def get_params_ui() -> Dict[str, Any]:
    st.warning("Bu metod MCMC ornekleme gerektirir; PyMC kurulu degilse Bayesian Normal yaklasimi kullanilir.")
    n_draws = st.slider("Örnekleme adımı (draws)", 100, 2000, 500, 100)
    n_tune = st.slider("Ayarlama adımı (tune)", 100, 1000, 500, 100)
    chains = st.selectbox("Zincir sayısı", [1, 2, 4], index=0)
    target_accept = st.slider("Hedef kabul oranı", 0.7, 0.99, 0.90, 0.01)
    return {"n_draws": n_draws, "n_tune": n_tune, "chains": chains, "target_accept": target_accept}


def _bayesian_normal_approx(df_num: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Fallback: sample from posterior predictive of multivariate normal."""
    X = df_num.values.copy().astype(float)
    n, p = X.shape
    mu = np.nanmean(X, axis=0)
    cov = np.zeros((p, p))
    obs_count = np.zeros((p, p))
    for i in range(n):
        obs = np.where(~np.isnan(X[i]))[0]
        for a in obs:
            for b in obs:
                cov[a, b] += (X[i, a] - mu[a]) * (X[i, b] - mu[b])
                obs_count[a, b] += 1
    cov = np.where(obs_count > 1, cov / (obs_count - 1), 1e-4)
    cov += 1e-4 * np.eye(p)

    X_imp = X.copy()
    for i in range(n):
        mis = np.isnan(X[i])
        if not mis.any():
            continue
        obs_idx = np.where(~mis)[0]
        mis_idx = np.where(mis)[0]
        if len(obs_idx) == 0:
            X_imp[i, mis_idx] = rng.multivariate_normal(mu[mis_idx], cov[np.ix_(mis_idx, mis_idx)])
            continue
        Smo = cov[np.ix_(mis_idx, obs_idx)]
        Soo = cov[np.ix_(obs_idx, obs_idx)]
        Soo_inv = np.linalg.pinv(Soo)
        Smm_cond = cov[np.ix_(mis_idx, mis_idx)] - Smo @ Soo_inv @ Smo.T + 1e-6 * np.eye(len(mis_idx))
        mu_cond = mu[mis_idx] + Smo @ Soo_inv @ (X[i, obs_idx] - mu[obs_idx])
        try:
            X_imp[i, mis_idx] = rng.multivariate_normal(mu_cond, Smm_cond)
        except Exception:
            X_imp[i, mis_idx] = mu_cond
    return pd.DataFrame(X_imp, columns=df_num.columns)


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    method_used = "PyMC NUTS"
    rng = np.random.default_rng(42)

    if not num_cols:
        return df_result, {"total_filled": 0, "method_used": "N/A — no numeric columns"}

    try:
        import pymc as pm
        import arviz as az

        n_draws = int(params.get("n_draws", 500))
        n_tune = int(params.get("n_tune", 500))
        chains = int(params.get("chains", 1))
        target_accept = float(params.get("target_accept", 0.9))

        X = df[num_cols].values.astype(float)
        n, p = X.shape
        obs_mask = ~np.isnan(X)
        mu_init = np.nanmean(X, axis=0)

        with pm.Model():
            mu_rv = pm.Normal("mu", mu=mu_init, sigma=np.nanstd(X, axis=0) + 1e-3, shape=p)
            sigma_rv = pm.HalfNormal("sigma", sigma=np.nanstd(X, axis=0) + 1e-3, shape=p)
            X_imp_rv = pm.Normal("X_imp", mu=mu_rv, sigma=sigma_rv, shape=(n, p))
            observed_data = pm.math.where(
                obs_mask, X_imp_rv, pm.math.zeros_like(X_imp_rv)
            )
            _ = pm.Normal("obs", mu=observed_data, sigma=1e-3,
                          observed=np.where(obs_mask, X, 0.0))
            trace = pm.sample(n_draws, tune=n_tune, chains=chains,
                              target_accept=target_accept, progressbar=False)
            X_post_mean = trace.posterior["X_imp"].mean(dim=("chain", "draw")).values
            df_result[num_cols] = X_post_mean

    except ImportError:
        df_imp = _bayesian_normal_approx(df[num_cols], rng)
        df_result[num_cols] = df_imp.values
        method_used = "Bayesian Normal Posterior Approx (PyMC not available)"
    except Exception as e:
        df_imp = _bayesian_normal_approx(df[num_cols], rng)
        df_result[num_cols] = df_imp.values
        method_used = f"Bayesian Normal Approx (PyMC error: {e})"

    metadata = {
        "method_used": method_used,
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
