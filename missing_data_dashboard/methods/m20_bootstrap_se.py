import pandas as pd
import numpy as np
import streamlit as st
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "20", "name": "Bootstrap Standard Errors", "name_tr": "Bootstrap Standart Hataları",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MCAR/MAR",
    "description": "B bootstrap yeniden örneklemi oluşturulur; her örneklem üzerinde imputation + tahmin yapılır; standart hatalar bootstrap dağılımından elde edilir.",
    "pros": ["Model varsayımı gerekmez", "Küçük örneklemde güçlü"],
    "cons": ["Hesaplama yoğun", "B yeterince büyük olmalı"],
    "reference": "Efron (1994), Ann Stat; Efron & Tibshirani (1993)",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"B": 100, "random_seed": 42}


def get_params_ui() -> Dict[str, Any]:
    B = st.slider("B (bootstrap örneklem sayısı)", 50, 500, 100, 10)
    random_seed = st.number_input("Rastgele tohum", value=42, step=1)
    return {"B": B, "random_seed": int(random_seed)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    B = int(params.get("B", 100))
    seed = int(params.get("random_seed", 42))
    rng = np.random.default_rng(seed)

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    n = len(df)
    boot_means = []

    for b in range(B):
        idx = rng.integers(0, n, size=n)
        df_boot = df.iloc[idx].reset_index(drop=True)
        imp = IterativeImputer(estimator=BayesianRidge(), max_iter=5, random_state=seed + b)
        arr = imp.fit_transform(df_boot[num_cols])
        boot_means.append(arr.mean(axis=0))

    boot_means_arr = np.array(boot_means)  # (B, p)
    bootstrap_se = boot_means_arr.std(axis=0, ddof=1)
    pooled_mean = boot_means_arr.mean(axis=0)

    # Final imputation: use mean imputer fitted on full data
    imp_final = IterativeImputer(estimator=BayesianRidge(), max_iter=10, random_state=seed)
    arr_final = imp_final.fit_transform(df[num_cols])
    df_result[num_cols] = arr_final

    metadata = {
        "B": B,
        "bootstrap_se": {c: round(float(se), 4) for c, se in zip(num_cols, bootstrap_se)},
        "pooled_mean": {c: round(float(m), 4) for c, m in zip(num_cols, pooled_mean)},
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
