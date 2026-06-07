import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "04", "name": "Conditional Mean Imputation", "name_tr": "Koşullu Ortalama Atama",
    "category": "Temel Yaklaşımlar", "assumption": "MAR",
    "description": "Eksik değerler, kategorik bir sütuna göre oluşturulan grupların ortalamasıyla doldurulur.",
    "pros": ["Grup farklılıklarını korur", "Basit ama daha bilgili"],
    "cons": ["Uygun gruplama değişkeni gerektirir", "Varyansı hâlâ düşürür"],
    "reference": "Little & Rubin (2020); Schafer & Graham (2002)",
    "complexity": "Düşük", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"group_col": None, "strategy": "mean"}


def get_params_ui() -> Dict[str, Any]:
    st.caption("Gruplama sütunu seçin (kategorik veya az değerli sayısal önerilir).")
    group_col = st.text_input("Gruplama sütunu adı", value="",
                              help="Boş bırakırsanız global ortalama kullanılır.")
    strategy = st.selectbox("Grup istatistiği", ["mean", "median"], index=0)
    return {"group_col": group_col.strip() or None, "strategy": strategy}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    df_result = df.copy()
    group_col = params.get("group_col")
    strategy = params.get("strategy", "mean")
    filled = 0

    num_cols = df_result.select_dtypes(include=[np.number]).columns.tolist()
    if group_col and group_col in df_result.columns:
        num_cols = [c for c in num_cols if c != group_col]

    for col in num_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        if group_col and group_col in df_result.columns:
            if strategy == "mean":
                group_stat = df_result.groupby(group_col, observed=True)[col].transform("mean")
            else:
                group_stat = df_result.groupby(group_col, observed=True)[col].transform("median")
            global_stat = df_result[col].mean() if strategy == "mean" else df_result[col].median()
            fill_series = group_stat.where(group_stat.notna(), global_stat)
        else:
            fill_val = df_result[col].mean() if strategy == "mean" else df_result[col].median()
            fill_series = pd.Series(fill_val, index=df_result.index)
        df_result.loc[missing_mask, col] = fill_series[missing_mask]
        filled += int(missing_mask.sum())

    metadata = {
        "group_column": group_col or "None (global)",
        "strategy": strategy,
        "total_filled": filled,
    }
    return df_result, metadata
