import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "25", "name": "Repeated Measures / Longitudinal",
    "name_tr": "Tekrarlı Ölçüm / Boylamsal Analiz",
    "category": "Zaman Serisi ve Uzamsal", "assumption": "MAR",
    "description": "Boylamsal verideki eksiklik için LOCF, BOCF veya doğrusal interpolasyon uygulanır.",
    "pros": ["Tekrarlı ölçüm yapısını kullanır", "Basit ve yorumlanabilir"],
    "cons": ["Model yanlış belirlenirse hatalı", "Yakınsama sorunları olabilir"],
    "reference": "Laird & Ware (1982), Biometrics; Fitzmaurice et al. (2011)",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"method": "locf", "id_col": "", "time_col": ""}


def get_params_ui() -> Dict[str, Any]:
    method = st.selectbox(
        "Yöntem",
        ["locf", "bocf", "linear_interpolation", "mixed_model"],
        format_func=lambda x: {
            "locf": "LOCF — Son Gözlem İleri Taşıma",
            "bocf": "BOCF — Taban Değer İleri Taşıma",
            "linear_interpolation": "Doğrusal İnterpolasyon",
            "mixed_model": "Karma Model (LME yaklaşımı)",
        }[x],
    )
    id_col = st.text_input("Birey/grup kimliği sütunu (boş → tüm veri tek grup)",
                           value="", help="Boylamsal veri için kişi ID'si")
    time_col = st.text_input("Zaman sütunu (boş → satır sırası kullanılır)", value="")
    return {"method": method, "id_col": id_col.strip(), "time_col": time_col.strip()}


def _apply_locf_bocf(series: pd.Series, method: str) -> pd.Series:
    if method == "locf":
        return series.ffill().bfill()
    else:  # bocf
        baseline = series.dropna().iloc[0] if not series.dropna().empty else np.nan
        return series.fillna(baseline)


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    method = params.get("method", "locf")
    id_col = params.get("id_col", "").strip()
    time_col = params.get("time_col", "").strip()

    df_result = df.copy()
    num_cols = df_result.select_dtypes(include=[np.number]).columns.tolist()
    if time_col and time_col in num_cols:
        num_cols = [c for c in num_cols if c != time_col]
    if id_col and id_col in df_result.columns:
        num_cols = [c for c in num_cols if c != id_col]

    filled = 0

    if method in ("locf", "bocf"):
        if id_col and id_col in df_result.columns:
            for col in num_cols:
                before = df_result[col].isnull().sum()
                df_result[col] = (
                    df_result.groupby(id_col, group_keys=False)[col]
                    .apply(lambda s: _apply_locf_bocf(s, method))
                )
                filled += int(before)
        else:
            for col in num_cols:
                before = df_result[col].isnull().sum()
                df_result[col] = _apply_locf_bocf(df_result[col], method)
                filled += int(before)

    elif method == "linear_interpolation":
        for col in num_cols:
            before = df_result[col].isnull().sum()
            if id_col and id_col in df_result.columns:
                df_result[col] = (
                    df_result.groupby(id_col, group_keys=False)[col]
                    .apply(lambda s: s.interpolate(method="linear").ffill().bfill())
                )
            else:
                df_result[col] = df_result[col].interpolate(method="linear").ffill().bfill()
            filled += int(before)

    elif method == "mixed_model":
        # LME approximated by group regression
        try:
            from sklearn.linear_model import LinearRegression
            for col in num_cols:
                missing_mask = df_result[col].isnull()
                if not missing_mask.any():
                    continue
                feature_cols = [c for c in num_cols if c != col]
                if time_col and time_col in df_result.columns:
                    feature_cols.append(time_col)
                if not feature_cols:
                    df_result[col] = df_result[col].ffill().bfill()
                    continue
                df_feat = df_result[feature_cols].fillna(df_result[feature_cols].median())
                train_mask = ~missing_mask
                model = LinearRegression().fit(df_feat[train_mask], df_result.loc[train_mask, col])
                df_result.loc[missing_mask, col] = model.predict(df_feat[missing_mask])
                filled += int(missing_mask.sum())
        except Exception:
            for col in num_cols:
                before = df_result[col].isnull().sum()
                df_result[col] = df_result[col].interpolate().ffill().bfill()
                filled += int(before)

    metadata = {
        "method": method, "id_column": id_col or "N/A", "time_column": time_col or "N/A",
        "total_filled": filled,
    }
    return df_result, metadata
