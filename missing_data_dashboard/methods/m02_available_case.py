import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "02", "name": "Available-Case Analysis", "name_tr": "Mevcut Vaka Analizi",
    "category": "Temel Yaklaşımlar", "assumption": "MCAR",
    "description": "Her analiz için mevcut tüm gözlemler kullanılır (pairwise deletion). Eksik olmayan çiftler için istatistik hesaplanır.",
    "pros": ["Complete-case'den daha fazla bilgi kullanır", "Esnektir"],
    "cons": ["Farklı analizlerde farklı örneklemler", "Tutarsız kovaryans matrisi riski"],
    "reference": "Little & Rubin (2020); Allison (2001)",
    "complexity": "Düşük", "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"stat": "mean"}


def get_params_ui() -> Dict[str, Any]:
    stat = st.selectbox("Hesaplanacak istatistik", ["mean", "median", "std"], index=0,
                        help="Pairwise available cases üzerinden hesaplanacak istatistik")
    return {"stat": stat}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    stat = params.get("stat", "mean")
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()

    # Fill each column independently with its available-case statistic
    filled = 0
    for col in num_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        available = df_result[col].dropna()
        if stat == "mean":
            fill_val = available.mean()
        elif stat == "median":
            fill_val = available.median()
        else:
            fill_val = available.std()
        df_result.loc[missing_mask, col] = fill_val
        filled += int(missing_mask.sum())

    metadata = {
        "strategy": f"Pairwise available-case ({stat})",
        "filled_values": filled,
        "numeric_columns_processed": len(num_cols),
    }
    return df_result, metadata
