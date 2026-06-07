import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "43", "name": "Yates (1933) Missing Cell Method", "name_tr": "Yates (1933) Eksik Hücre Yöntemi",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MCAR",
    "description": "Yates'in 1933 tarihli orijinal yöntemi: faktöriyel tasarımlarda eksik gözlemler, SS_error minimize eden formülle tahminen doldurulur.",
    "pros": ["Tarihsel önemi", "Analitik çözüm"],
    "cons": ["Tek eksik değer için tasarlanmış", "Modern MI ile büyük ölçüde geçersiz"],
    "reference": "Yates (1933), Empire J Exp Agric",
    "complexity": "Düşük", "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"factor_col": "", "block_col": ""}


def get_params_ui() -> Dict[str, Any]:
    factor_col = st.text_input("Faktör sütunu (boş → otomatik)", value="")
    block_col = st.text_input("Blok sütunu (boş → otomatik)", value="")
    return {
        "factor_col": factor_col.strip(),
        "block_col": block_col.strip(),
    }


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    factor_col = params.get("factor_col", "").strip()
    block_col = params.get("block_col", "").strip()

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    filled = 0

    if not num_cols:
        return df_result, {"total_filled": 0}

    # Identify factor and block from categorical or numeric columns
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    if not factor_col or factor_col not in df.columns:
        factor_col = cat_cols[0] if cat_cols else (num_cols[1] if len(num_cols) > 1 else None)
    if not block_col or block_col not in df.columns:
        block_col = cat_cols[1] if len(cat_cols) > 1 else (cat_cols[0] if cat_cols and factor_col != cat_cols[0] else None)

    outcome_col = num_cols[0]
    missing_mask = df_result[outcome_col].isnull()

    if not missing_mask.any():
        return df_result, {"total_filled": 0}

    if factor_col and block_col and factor_col in df.columns and block_col in df.columns:
        # Yates formula: y_miss = (t * T_r + b * T_c - G) / ((t-1)(b-1))
        # t = # treatments, b = # blocks, T_r = row total, T_c = col total, G = grand total
        for idx in df_result[missing_mask].index:
            f_val = df_result.loc[idx, factor_col]
            b_val = df_result.loc[idx, block_col]
            T_r = df_result[df_result[factor_col] == f_val][outcome_col].sum(skipna=True)
            T_c = df_result[df_result[block_col] == b_val][outcome_col].sum(skipna=True)
            G = df_result[outcome_col].sum(skipna=True)
            t = df_result[factor_col].nunique()
            b = df_result[block_col].nunique()
            denom = (t - 1) * (b - 1)
            if denom > 0:
                yates_val = (t * T_r + b * T_c - G) / denom
            else:
                yates_val = df_result[outcome_col].mean()
            df_result.loc[idx, outcome_col] = yates_val
            filled += 1
    else:
        # Fallback: row/column mean where available
        grand_mean = df_result[outcome_col].mean()
        df_result.loc[missing_mask, outcome_col] = grand_mean
        filled += int(missing_mask.sum())

    metadata = {
        "factor_column": factor_col, "block_column": block_col,
        "outcome_column": outcome_col, "total_filled": filled,
    }
    return df_result, metadata
