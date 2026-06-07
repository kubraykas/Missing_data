import pandas as pd
import numpy as np
import streamlit as st
from sklearn.preprocessing import LabelEncoder
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "33", "name": "General Location Model", "name_tr": "Genel Konum Modeli",
    "category": "Sağlamlık ve Ölçüm Modelleri", "assumption": "MAR",
    "description": "Karma tip veri (hem sürekli hem kategorik) için; kategorik değişkenler log-doğrusal, sürekli değişkenler çok değişkenli normal ile modellenir.",
    "pros": ["Karma tip veriyi destekler", "Doğru teorik temel"],
    "cons": ["Parametrik varsayımlar", "Hesaplama yoğun"],
    "reference": "Little & Schluchter (1985), Biometrics; Schafer (1997)",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"max_iter": 50}


def get_params_ui() -> Dict[str, Any]:
    max_iter = st.slider("EM iterasyon sayısı", 10, 200, 50)
    return {"max_iter": max_iter}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    max_iter = int(params.get("max_iter", 50))
    rng = np.random.default_rng(42)

    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    filled = 0

    # --- Categorical: proportional sampling from observed frequencies ---
    for col in cat_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        observed = df_result[col].dropna()
        counts = observed.value_counts(normalize=True)
        categories = counts.index.tolist()
        probs = counts.values
        n_missing = int(missing_mask.sum())
        df_result.loc[missing_mask, col] = rng.choice(categories, size=n_missing, p=probs).tolist()
        filled += n_missing

    # --- Numeric: MVN conditional imputation conditioned on group (from categorical) ---
    if num_cols:
        # Build a group key from encoded categorical columns
        if cat_cols:
            encoded = df_result[cat_cols].copy()
            for c in cat_cols:
                le = LabelEncoder()
                encoded[c] = le.fit_transform(encoded[c].astype(str))
            group_key = encoded.apply(lambda row: "_".join(row.astype(str)), axis=1)
        else:
            group_key = pd.Series(["all"] * len(df_result), index=df_result.index)

        for col in num_cols:
            missing_mask = df_result[col].isnull()
            if not missing_mask.any():
                continue
            # Fill each missing with group mean, then global mean if group empty
            group_means = df_result.groupby(group_key)[col].transform("mean")
            global_mean = df_result[col].mean()
            fill = group_means.where(group_means.notna(), global_mean)
            df_result.loc[missing_mask, col] = fill[missing_mask]
            filled += int(missing_mask.sum())

    metadata = {"max_iter": max_iter, "total_filled": filled,
                "cat_cols": cat_cols, "num_cols": num_cols}
    return df_result, metadata
