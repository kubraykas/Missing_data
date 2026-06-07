import pandas as pd
import numpy as np
import streamlit as st
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "21", "name": "Jackknife", "name_tr": "Bıçak Çakısı Yöntemi",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MCAR/MAR",
    "description": "Her seferinde bir gözlem çıkarılarak n model kurulur; standart hatalar bu n tahminin varyansından hesaplanır.",
    "pros": ["Deterministik", "Bias düzeltmesi mümkün"],
    "cons": ["n büyüdükçe yavaş", "Yalnızca düzgün istatistiklerde geçerli"],
    "reference": "Quenouille (1949); Tukey (1958)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_rows": 200}


def get_params_ui() -> Dict[str, Any]:
    max_rows = st.slider(
        "Maksimum gözlem sayısı (Jackknife n ile doğrusal büyür)",
        50, 500, 200, 50,
        help="Büyük veri setlerinde subset kullanılır",
    )
    return {"max_rows": max_rows}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_rows = int(params.get("max_rows", 200))
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    df_sub = df.head(max_rows).copy()
    n = len(df_sub)
    jack_means = []

    for i in range(n):
        df_leave = df_sub.drop(index=df_sub.index[i])
        imp = IterativeImputer(estimator=BayesianRidge(), max_iter=5, random_state=0)
        arr = imp.fit_transform(df_leave[num_cols])
        jack_means.append(arr.mean(axis=0))

    jack_means_arr = np.array(jack_means)  # (n, p)
    jack_mean_overall = jack_means_arr.mean(axis=0)
    jack_se = np.sqrt((n - 1) / n * np.sum((jack_means_arr - jack_mean_overall) ** 2, axis=0))

    # Final imputation on full data
    imp_final = IterativeImputer(estimator=BayesianRidge(), max_iter=10, random_state=0)
    arr_final = imp_final.fit_transform(df[num_cols])
    df_result[num_cols] = arr_final

    metadata = {
        "n_jackknife": n,
        "jackknife_se": {c: round(float(se), 4) for c, se in zip(num_cols, jack_se)},
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
