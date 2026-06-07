import pandas as pd
import numpy as np
import streamlit as st
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "28", "name": "Measurement Error Models", "name_tr": "Ölçüm Hatası Modelleri",
    "category": "Sağlamlık ve Ölçüm Modelleri", "assumption": "MAR",
    "description": "SIMEX yöntemi ile ölçüm hatası düzeltmesi; eksik değerler EM ile atanır ve ardından hata düzeltmesi uygulanır.",
    "pros": ["Hem hata hem eksikliği yönetir", "Daha doğru parametre tahmini"],
    "cons": ["Hata varyansı bilinmeli veya tahmin edilmeli"],
    "reference": "Carroll et al. (2006), Measurement Error in Nonlinear Models",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"sigma_u": 0.1, "max_iter": 10}


def get_params_ui() -> Dict[str, Any]:
    sigma_u = st.slider("Ölçüm hatası std (σ_u)", 0.0, 2.0, 0.1, 0.01,
                        help="Bilinen ya da tahmin edilen ölçüm hatası standart sapması")
    max_iter = st.slider("EM iterasyon (atama için)", 5, 50, 10)
    return {"sigma_u": float(sigma_u), "max_iter": max_iter}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    sigma_u = float(params.get("sigma_u", 0.1))
    max_iter = int(params.get("max_iter", 10))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    # Step 1: EM imputation
    imp = IterativeImputer(max_iter=max_iter, random_state=42)
    X_imp = imp.fit_transform(df[num_cols])

    # Step 2: SIMEX-style attenuation correction
    # Correction factor: lambda = sigma_x^2 / (sigma_x^2 + sigma_u^2)
    sigma_x = X_imp.std(axis=0)
    lambda_factor = sigma_x ** 2 / (sigma_x ** 2 + sigma_u ** 2 + 1e-12)

    # Shift imputed values toward mean corrected for attenuation
    grand_mean = X_imp.mean(axis=0)
    X_corrected = grand_mean + (X_imp - grand_mean) / (lambda_factor + 1e-12)

    df_result[num_cols] = X_corrected

    metadata = {
        "sigma_u": sigma_u,
        "attenuation_factors": {c: round(float(l), 4) for c, l in zip(num_cols, lambda_factor)},
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
