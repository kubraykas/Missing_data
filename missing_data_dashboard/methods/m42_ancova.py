import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "42", "name": "ANCOVA with Missing Outcomes", "name_tr": "ANCOVA ile Eksik Sonuç Değişkeni",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MAR",
    "description": "Kovaryans analizi modelinde (ANCOVA) eksik sonuç değişkenleri EM/MI ile doldurularak grup karşılaştırmaları yapılır.",
    "pros": ["Kovaryatları kullanır", "Etkin tahmin"],
    "cons": ["Doğrusal model varsayımı"],
    "reference": "Little (1992), J Am Stat Assoc; Rubin (1987)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"outcome_col": "", "max_iter": 50}


def get_params_ui() -> Dict[str, Any]:
    outcome_col = st.text_input("Sonuç sütunu (boş → ilk sayısal sütun)", value="")
    max_iter = st.slider("EM iterasyon", 10, 200, 50)
    return {"outcome_col": outcome_col.strip(), "max_iter": max_iter}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    outcome_col = params.get("outcome_col", "").strip()
    max_iter = int(params.get("max_iter", 50))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()

    if not num_cols:
        return df_result, {"total_filled": 0}
    if not outcome_col or outcome_col not in num_cols:
        outcome_col = num_cols[0]

    covariate_cols = [c for c in num_cols if c != outcome_col]
    filled = 0

    # Impute covariates first
    if covariate_cols:
        before = int(df[covariate_cols].isnull().sum().sum())
        imp = IterativeImputer(max_iter=max_iter, random_state=42)
        df_result[covariate_cols] = imp.fit_transform(df_result[covariate_cols])
        filled += before

    # Impute outcome using ANCOVA (regression on covariates)
    outcome_missing = df[outcome_col].isnull()
    if outcome_missing.any():
        if covariate_cols:
            train_mask = ~outcome_missing
            X_train = df_result[covariate_cols][train_mask].values
            y_train = df[outcome_col][train_mask].values
            X_pred = df_result[covariate_cols][outcome_missing].values
            model = LinearRegression()
            model.fit(X_train, y_train)
            df_result.loc[outcome_missing, outcome_col] = model.predict(X_pred)
            filled += int(outcome_missing.sum())
            r2 = model.score(X_train, y_train)
        else:
            df_result.loc[outcome_missing, outcome_col] = df[outcome_col].mean()
            filled += int(outcome_missing.sum())
            r2 = None
    else:
        r2 = None

    metadata = {
        "outcome_column": outcome_col,
        "covariate_columns": covariate_cols,
        "ancova_r2": round(r2, 4) if r2 is not None else None,
        "total_filled": filled,
    }
    return df_result, metadata
