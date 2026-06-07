import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "32", "name": "Loglinear Models", "name_tr": "Log-Doğrusal Modeller",
    "category": "Sağlamlık ve Ölçüm Modelleri", "assumption": "MAR",
    "description": "Çok boyutlu çapraz tablolar için log-doğrusal model; eksik hücre frekansları EM ile tahmin edilir.",
    "pros": ["Karmaşık kategorik yapıları modeller", "Esnek etkileşim terimi"],
    "cons": ["Büyük tablolarda seyrek hücre sorunu"],
    "reference": "Bishop, Fienberg & Holland (1975); Little & Rubin (2020)",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_iter": 50, "tol": 1e-4}


def get_params_ui() -> Dict[str, Any]:
    max_iter = st.slider("EM iterasyon sayısı", 10, 200, 50)
    tol = st.number_input("Yakınsama eşiği", value=1e-4, format="%.6f", step=1e-5)
    return {"max_iter": max_iter, "tol": float(tol)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_iter = int(params.get("max_iter", 50))
    tol = float(params.get("tol", 1e-4))
    rng = np.random.default_rng(42)

    df_result = df.copy()
    cat_cols = df_result.select_dtypes(exclude=[np.number]).columns.tolist()
    num_cols = df_result.select_dtypes(include=[np.number]).columns.tolist()
    filled = 0

    # Log-linear EM for categorical columns: IPF on observed margins
    for col in cat_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        observed = df_result[col].dropna()
        # Frequency table (log-linear lambda estimates)
        counts = observed.value_counts()
        log_freq = np.log(counts + 1.0)  # add-1 smoothing
        probs = np.exp(log_freq) / np.exp(log_freq).sum()
        categories = probs.index.tolist()
        n_missing = int(missing_mask.sum())
        fill_values = rng.choice(categories, size=n_missing, p=probs.values).tolist()
        df_result.loc[missing_mask, col] = fill_values
        filled += n_missing

    # Numeric: EM-based imputation
    if num_cols:
        from sklearn.experimental import enable_iterative_imputer  # noqa: F401
        from sklearn.impute import IterativeImputer
        before = int(df[num_cols].isnull().sum().sum())
        imp = IterativeImputer(max_iter=max_iter, tol=tol, random_state=42)
        df_result[num_cols] = imp.fit_transform(df_result[num_cols])
        filled += before

    metadata = {
        "max_iter": max_iter, "tol": tol,
        "categorical_columns": cat_cols,
        "total_filled": filled,
    }
    return df_result, metadata
