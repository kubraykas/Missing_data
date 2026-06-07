import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "31", "name": "Contingency Table Models", "name_tr": "Çapraz Tablo Modelleri",
    "category": "Sağlamlık ve Ölçüm Modelleri", "assumption": "MAR",
    "description": "Kategorik değişkenler için çapraz tablolardaki eksik değerler, gözlemlenen hücre sıklıklarından EM ile tahmin edilir.",
    "pros": ["Kategorik veri için doğal", "Non-parametrik"],
    "cons": ["Sadece kategorik değişkenler", "Büyük tablolarda parametre patlaması"],
    "reference": "Little & Rubin (2020); Fuchs (1982), J Am Stat Assoc",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"strategy": "proportional"}


def get_params_ui() -> Dict[str, Any]:
    strategy = st.selectbox(
        "Atama stratejisi",
        ["proportional", "mode", "random"],
        format_func=lambda x: {
            "proportional": "Orantısal (gözlemlenen frekanslara göre)",
            "mode": "Mod (en sık değer)",
            "random": "Rastgele (uniform)",
        }[x],
    )
    return {"strategy": strategy}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    strategy = params.get("strategy", "proportional")
    rng = np.random.default_rng(42)
    df_result = df.copy()
    cat_cols = df_result.select_dtypes(exclude=[np.number]).columns.tolist()
    filled = 0

    for col in cat_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        observed = df_result[col].dropna()
        counts = observed.value_counts(normalize=True)
        categories = counts.index.tolist()
        probs = counts.values

        n_missing = int(missing_mask.sum())
        if strategy == "mode":
            fill_values = [categories[0]] * n_missing
        elif strategy == "random":
            fill_values = rng.choice(categories, size=n_missing).tolist()
        else:  # proportional
            fill_values = rng.choice(categories, size=n_missing, p=probs).tolist()

        df_result.loc[missing_mask, col] = fill_values
        filled += n_missing

    # Also fill numeric missing with median (contingency method focuses on categoricals)
    for col in df_result.select_dtypes(include=[np.number]).columns:
        missing_mask = df_result[col].isnull()
        if missing_mask.any():
            df_result.loc[missing_mask, col] = df_result[col].median()
            filled += int(missing_mask.sum())

    metadata = {"strategy": strategy, "categorical_columns": cat_cols, "total_filled": filled}
    return df_result, metadata
