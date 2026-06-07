import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "40", "name": "Post-Stratification", "name_tr": "Tabaka Sonrası Ağırlıklandırma",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MCAR",
    "description": "Nüfus dağılımı bilindiğinde gözlemlenen hücrelere ağırlık atanır; eksik değerler ağırlıklandırılmış hücre ortalamaları ile doldurulur.",
    "pros": ["Nüfus bilgisi varsa verimli", "Basit yorumlama"],
    "cons": ["Nüfus büyüklükleri gerekir", "Büyük hücre tabloları sorunlu"],
    "reference": "Little & Vartivarian (2003); Survey Methodology",
    "complexity": "Düşük", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"strata_col": ""}


def get_params_ui() -> Dict[str, Any]:
    strata_col = st.text_input(
        "Tabaka değişkeni (boş → otomatik gruplar)", value="",
        help="Nüfus bilgisi için kullanılacak kategorik/sayısal sütun"
    )
    return {"strata_col": strata_col.strip()}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    strata_col = params.get("strata_col", "").strip()
    df_result = df.copy()
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    filled = 0

    if strata_col and strata_col in df.columns:
        group_col = strata_col
    else:
        # Build auto-strata by quartile on first numeric column
        if num_cols:
            ref = df[num_cols[0]].fillna(df[num_cols[0]].mean())
            df_result["_stratum_"] = pd.qcut(ref, q=4, labels=False, duplicates="drop")
            group_col = "_stratum_"
        else:
            group_col = None

    if group_col is None:
        # Global mean fallback
        for col in num_cols:
            mask = df_result[col].isnull()
            if mask.any():
                df_result.loc[mask, col] = df_result[col].mean()
                filled += int(mask.sum())
        return df_result, {"total_filled": filled}

    for col in num_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        group_means = df_result.groupby(group_col)[col].transform("mean")
        global_mean = df_result[col].mean()
        fill = group_means.where(group_means.notna(), global_mean)
        df_result.loc[missing_mask, col] = fill[missing_mask]
        filled += int(missing_mask.sum())

    if "_stratum_" in df_result.columns:
        df_result.drop(columns=["_stratum_"], inplace=True)

    metadata = {"strata_column": group_col, "total_filled": filled}
    return df_result, metadata
