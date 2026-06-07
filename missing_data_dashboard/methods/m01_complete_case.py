import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "01", "name": "Complete-Case Analysis", "name_tr": "Tam Vaka Analizi",
    "category": "Temel Yaklaşımlar", "assumption": "MCAR",
    "description": "Yalnızca hiç eksik değer içermeyen gözlemler analitik işleme alınır. Eksik satırlar listwise silinir.",
    "pros": ["Hesaplama açısından basit", "MCAR altında yansızsız"],
    "cons": ["MCAR varsayımı pratikte nadiren sağlanır", "Yüksek eksiklikte güç kaybı"],
    "reference": "Little & Rubin (2020), Statistical Analysis with Missing Data, Wiley",
    "complexity": "Düşük", "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {}


def get_params_ui() -> Dict[str, Any]:
    st.write("Bu yöntem için ek parametre gerekmiyor.")
    return {}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    df_result = df.dropna().reset_index(drop=True)
    metadata = {
        "original_rows": len(df),
        "result_rows": len(df_result),
        "removed_rows": len(df) - len(df_result),
        "completion_rate": f"{len(df_result)/len(df):.1%}" if len(df) else "N/A",
    }
    return df_result, metadata
