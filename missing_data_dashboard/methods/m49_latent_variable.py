import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "49", "name": "Latent Variable / Factor Analysis Imputation",
    "name_tr": "Gizli Değişken / Faktör Analizi Ataması",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MAR",
    "description": "EM ile faktör yapısı (gizli değişkenler) tahmin edilir; ardından her eksik değer gizli değişken beklentisinden elde edilir.",
    "pros": ["Boyut indirgemesi ile gürültü azaltır", "Güçlü veri yapısı modeli"],
    "cons": ["Faktör sayısı seçimi önemli", "Döndürme belirsizliği"],
    "reference": "Rubin & Thayer (1982), Psychometrika; Expectation-Maximization for FA",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"n_factors": 2, "max_iter": 100, "rotation": "none"}


def get_params_ui() -> Dict[str, Any]:
    n_factors = st.slider("Faktör sayısı", 1, 10, 2)
    max_iter = st.slider("EM iterasyon", 20, 300, 100)
    rotation = st.selectbox("Döndürme", ["none", "varimax"])
    return {"n_factors": n_factors, "max_iter": max_iter, "rotation": rotation}


def _varimax(loadings: np.ndarray, tol: float = 1e-6, max_iter: int = 1000) -> np.ndarray:
    """Varimax rotation."""
    p, k = loadings.shape
    rotation_matrix = np.eye(k)
    for _ in range(max_iter):
        old = rotation_matrix.copy()
        for i in range(k):
            for j in range(i + 1, k):
                x = loadings @ rotation_matrix
                u = x[:, i] ** 2 - x[:, j] ** 2
                v = 2 * x[:, i] * x[:, j]
                A = v.sum()
                B = u.sum()
                C = (v ** 2 - u ** 2).sum() + 2 * (v * u).sum()
                D = 2 * v.dot(u)
                num = D - 2 * A * B / p
                den = C - (A ** 2 - B ** 2) / p
                if abs(den) > 1e-12:
                    angle = 0.25 * np.arctan2(num, den)
                    rot = np.eye(k)
                    rot[i, i] = rot[j, j] = np.cos(angle)
                    rot[i, j] = -np.sin(angle)
                    rot[j, i] = np.sin(angle)
                    rotation_matrix = rotation_matrix @ rot
        if np.max(np.abs(rotation_matrix - old)) < tol:
            break
    return loadings @ rotation_matrix


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    n_factors = int(params.get("n_factors", 2))
    max_iter = int(params.get("max_iter", 100))
    rotation = params.get("rotation", "none")

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    X = df[num_cols].values.astype(float)
    n, p = X.shape
    k = min(n_factors, p, n - 1)

    # Initialize: fill NaN with column mean
    X_imp = X.copy()
    for j in range(p):
        m = np.isnan(X_imp[:, j])
        X_imp[m, j] = np.nanmean(X[:, j])

    mu = X_imp.mean(axis=0)
    X_cent = X_imp - mu

    from sklearn.decomposition import PCA
    pca = PCA(n_components=k)
    pca.fit(X_cent)
    Lambda = pca.components_.T * np.sqrt(pca.explained_variance_)  # p x k loadings
    Psi = np.diag(np.maximum(np.diag(np.cov(X_cent.T)) - np.sum(Lambda ** 2, axis=1), 1e-6))

    for it in range(max_iter):
        # E-step: compute factor scores
        Sigma = Lambda @ Lambda.T + Psi
        Sigma_inv = np.linalg.pinv(Sigma)
        F = X_cent @ Sigma_inv @ Lambda  # n x k

        # Impute step: X_imp = F @ Lambda^T + mu
        X_new = F @ Lambda.T + mu
        for i in range(n):
            mis = np.isnan(X[i])
            if not mis.any():
                X_new[i] = X[i]

        # M-step
        mu = X_new.mean(axis=0)
        X_cent = X_new - mu
        pca.fit(X_cent)
        Lambda = pca.components_.T * np.sqrt(pca.explained_variance_)
        Psi = np.diag(np.maximum(np.diag(np.cov(X_cent.T)) - np.sum(Lambda ** 2, axis=1), 1e-6))

        if np.max(np.abs(X_new - X_imp)) < 1e-5:
            X_imp = X_new
            break
        X_imp = X_new

    if rotation == "varimax" and k > 1:
        Lambda = _varimax(Lambda)

    df_result[num_cols] = X_imp
    metadata = {
        "n_factors": k, "max_iter": max_iter, "rotation": rotation,
        "explained_variance_pct": list((pca.explained_variance_ratio_ * 100).round(2)),
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
