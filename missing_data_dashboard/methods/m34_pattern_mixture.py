import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "34", "name": "Pattern Mixture Models", "name_tr": "Örüntü Karışım Modelleri",
    "category": "MNAR ve Duyarlılık", "assumption": "MNAR",
    "description": "Eksiklik örüntüsüne göre alt gruplar oluşturulur; her grup ayrı model kurulur ve delta parametresi ile duyarlılık analizi yapılır.",
    "pros": ["MNAR için doğrudan model", "Şeffaf varsayım yapısı", "Duyarlılık analizi"],
    "cons": ["Tanımlama kısıtı gerekir", "Küçük örüntü gruplarında güç kaybı"],
    "reference": "Little (1993), J Am Stat Assoc; Molenberghs & Kenward (2007)",
    "complexity": "Yüksek", "mcar_ok": False, "mar_ok": True, "mnar_ok": True,
}
DEFAULT_PARAMS: Dict[str, Any] = {"delta": 0.0, "target_col": ""}


def get_params_ui() -> Dict[str, Any]:
    target_col = st.text_input("Hedef sütun (boş → ilk sayısal sütun)", value="")
    delta = st.slider(
        "Delta (σ birimiyle kayma)", -3.0, 3.0, 0.0, 0.1,
        help="δ>0: eksik değerler gözlemlenenden büyük; δ<0: küçük",
    )
    return {"target_col": target_col.strip(), "delta": float(delta)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    target_col = params.get("target_col", "").strip()
    delta = float(params.get("delta", 0.0))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not num_cols:
        return df.copy(), {"total_filled": 0}
    if not target_col or target_col not in num_cols:
        target_col = num_cols[0]

    df_result = df.copy()
    filled = 0

    # Impute all numeric columns first with column mean
    for col in num_cols:
        mask = df_result[col].isnull()
        if mask.any():
            df_result.loc[mask, col] = df_result[col].mean()
            filled += int(mask.sum())

    # Apply delta shift to the target column's imputed values
    original_missing_mask = df[target_col].isnull()
    if original_missing_mask.any():
        sigma = float(df[target_col].std(ddof=1))
        df_result.loc[original_missing_mask, target_col] += delta * sigma

    metadata = {
        "target_column": target_col,
        "delta": delta,
        "delta_magnitude_sigma": abs(delta),
        "total_filled": filled,
    }
    return df_result, metadata
