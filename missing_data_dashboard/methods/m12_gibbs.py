import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "12", "name": "Gibbs Sampling", "name_tr": "Gibbs Örneklemesi",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Her değişken için tam koşullu dağılımdan sırayla örnekleme yapılarak çok değişkenli normal ardıl dağılıma yaklaşılır.",
    "pros": ["Tam ardıl dağılım", "Çok değişkenli yapıları doğru işler"],
    "cons": ["Yavaş yakınsama", "Zincir karıştırma kontrolü gerekir"],
    "reference": "Gelfand & Smith (1990), J Am Stat Assoc; Schafer (1997)",
    "complexity": "Çok Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"n_iter": 1000, "burn_in": 200, "random_seed": 42}


def get_params_ui() -> Dict[str, Any]:
    n_iter = st.slider("Gibbs iterasyon sayısı", 100, 5000, 1000, 100)
    burn_in = st.slider("Burn-in (atılacak ilk iterasyon)", 50, 2000, 200, 50)
    random_seed = st.number_input("Rastgele tohum", value=42, step=1)
    return {"n_iter": n_iter, "burn_in": burn_in, "random_seed": int(random_seed)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    n_iter = int(params.get("n_iter", 1000))
    burn_in = int(params.get("burn_in", 200))
    rng = np.random.default_rng(int(params.get("random_seed", 42)))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()

    if not num_cols:
        return df_result, {"total_filled": 0}

    X = df[num_cols].values.astype(float)
    n, p = X.shape
    obs_matrix = ~np.isnan(X)

    # Initialise with column means
    X_cur = X.copy()
    for j in range(p):
        mask = np.isnan(X_cur[:, j])
        X_cur[mask, j] = np.nanmean(X[:, j])

    samples = []
    for it in range(n_iter):
        for j in range(p):
            missing_rows = np.where(np.isnan(X[:, j]))[0]
            if len(missing_rows) == 0:
                continue
            other = [k for k in range(p) if k != j]
            if not other:
                X_cur[missing_rows, j] = rng.normal(
                    np.nanmean(X[:, j]), np.nanstd(X[:, j]), len(missing_rows)
                )
                continue
            # Conditional mean/variance from MVN
            Sigma = np.cov(X_cur.T, bias=False) + 1e-6 * np.eye(p)
            mu = X_cur.mean(axis=0)
            S_oo = Sigma[np.ix_(other, other)]
            S_jo = Sigma[j, other][np.newaxis, :]
            S_oo_inv = np.linalg.pinv(S_oo)
            cond_var = max(float(Sigma[j, j] - (S_jo @ S_oo_inv @ S_jo.T)[0, 0]), 1e-6)
            for row in missing_rows:
                cond_mean = mu[j] + float(S_jo @ S_oo_inv @ (X_cur[row, other] - mu[other]))
                X_cur[row, j] = rng.normal(cond_mean, np.sqrt(cond_var))

        if it >= burn_in:
            samples.append(X_cur.copy())

    X_post_mean = np.stack(samples, axis=0).mean(axis=0) if samples else X_cur
    df_result[num_cols] = X_post_mean

    metadata = {
        "n_iter": n_iter, "burn_in": burn_in,
        "effective_samples": len(samples),
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
