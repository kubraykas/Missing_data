import pandas as pd
import numpy as np
import streamlit as st
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "36", "name": "Shared Parameter Models", "name_tr": "Ortak Parametre Modelleri",
    "category": "MNAR ve Duyarlılık", "assumption": "MNAR",
    "description": "Veri ve eksiklik sürecinin ortak gizli değişkenlere bağlı olduğu varsayılır. Boylamsal verinin geri çekilme süreciyle modellemesinde yaygındır.",
    "pros": ["Biyomedikal veride güçlü", "Esnek gizli yapı"],
    "cons": ["Model karmaşıklığı yüksek", "Tanımlama zor"],
    "reference": "Wu & Carroll (1988), Biometrics",
    "complexity": "Çok Yüksek", "mcar_ok": False, "mar_ok": False, "mnar_ok": True,
}
DEFAULT_PARAMS: Dict[str, Any] = {"latent_dim": 1, "max_iter": 50}


def get_params_ui() -> Dict[str, Any]:
    latent_dim = st.slider("Gizli değişken boyutu", 1, 5, 1)
    max_iter = st.slider("EM iterasyon", 10, 100, 50)
    return {"latent_dim": latent_dim, "max_iter": max_iter}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    latent_dim = int(params.get("latent_dim", 1))
    max_iter = int(params.get("max_iter", 50))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    # Shared parameter model approximation:
    # Step 1: Estimate latent variable scores from PCA on observed data
    from sklearn.decomposition import PCA
    X = df[num_cols].values.astype(float)
    n, p = X.shape
    X_obs = X.copy()
    for j in range(p):
        m = np.isnan(X_obs[:, j])
        X_obs[m, j] = np.nanmean(X[:, j])

    pca = PCA(n_components=min(latent_dim, p))
    latent_scores = pca.fit_transform(X_obs)

    # Step 2: Shared parameter: both outcome and missingness depend on latent scores
    # Impute each column using latent scores as features
    from sklearn.linear_model import LinearRegression
    filled = 0
    for col_idx, col in enumerate(num_cols):
        missing_mask = df[col].isnull()
        if not missing_mask.any():
            continue
        X_train = latent_scores[~missing_mask.values]
        y_train = X[~missing_mask.values, col_idx]
        X_pred = latent_scores[missing_mask.values]
        if len(X_train) < 2:
            continue
        model = LinearRegression().fit(X_train, y_train)
        df_result.loc[missing_mask, col] = model.predict(X_pred)
        filled += int(missing_mask.sum())

    metadata = {
        "latent_dim": latent_dim, "max_iter": max_iter,
        "explained_variance": list(pca.explained_variance_ratio_.round(4)),
        "total_filled": filled,
    }
    return df_result, metadata
