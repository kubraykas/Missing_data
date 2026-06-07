import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "03", "name": "Mean Imputation", "name_tr": "Ortalama Atama",
    "category": "Temel Yaklaşımlar", "assumption": "MCAR",
    "description": "Sayısal eksik değerler sütun ortalamasıyla, kategorik eksik değerler modla (en sık değer) doldurulur.",
    "pros": ["Çok hızlı", "Uygulaması trivial", "Ortalama korunur"],
    "cons": ["Varyansı hafifletir", "Korelasyonları bozar"],
    "reference": "Donders et al. (2006), J Clin Epidemiol",
    "complexity": "Düşük", "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"strategy_numeric": "mean", "strategy_cat": "mode"}


def get_params_ui() -> Dict[str, Any]:
    strategy_numeric = st.selectbox("Sayısal sütun stratejisi", ["mean", "median"], index=0)
    strategy_cat = st.selectbox("Kategorik sütun stratejisi", ["mode", "constant"], index=0)
    constant = ""
    if strategy_cat == "constant":
        constant = st.text_input("Sabit değer", value="Unknown")
    return {"strategy_numeric": strategy_numeric, "strategy_cat": strategy_cat, "constant": constant}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    df_result = df.copy()
    strategy_num = params.get("strategy_numeric", "mean")
    strategy_cat = params.get("strategy_cat", "mode")
    constant = params.get("constant", "Unknown")
    filled = 0

    for col in df_result.columns:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        if pd.api.types.is_numeric_dtype(df_result[col]):
            fill_val = df_result[col].mean() if strategy_num == "mean" else df_result[col].median()
        else:
            if strategy_cat == "mode":
                mode_vals = df_result[col].mode()
                fill_val = mode_vals.iloc[0] if len(mode_vals) > 0 else constant
            else:
                fill_val = constant
        df_result.loc[missing_mask, col] = fill_val
        filled += int(missing_mask.sum())

    metadata = {
        "strategy_numeric": strategy_num,
        "strategy_categorical": strategy_cat,
        "total_filled": filled,
    }
    return df_result, metadata
