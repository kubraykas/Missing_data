import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "26", "name": "Time Series Missing Data", "name_tr": "Zaman Serisi Eksik Veri",
    "category": "Zaman Serisi ve Uzamsal", "assumption": "MAR",
    "description": "Zaman serisi verilerindeki eksiklik için LOCF, doğrusal/kübik/spline interpolasyon veya ARIMA tabanlı tahmin kullanılır.",
    "pros": ["Zamana bağlı yapıyı kullanır", "Birden fazla yöntem sunar"],
    "cons": ["Ardışık bağımlılık varsayımı", "Uzun boşluklarda hata birikir"],
    "reference": "Harvey (1990); Shumway & Stoffer (2017)",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"method": "linear", "order": 3}


def get_params_ui() -> Dict[str, Any]:
    method = st.selectbox(
        "İnterpolasyon yöntemi",
        ["linear", "quadratic", "cubic", "spline", "akima", "locf", "arima"],
        format_func=lambda x: {
            "linear": "Doğrusal", "quadratic": "İkinci dereceden",
            "cubic": "Kübik", "spline": "Spline", "akima": "Akima",
            "locf": "LOCF", "arima": "ARIMA tahmini",
        }.get(x, x),
    )
    order = 3
    if method in ("spline", "polynomial"):
        order = st.slider("Spline derecesi", 1, 5, 3)
    return {"method": method, "order": order}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    method = params.get("method", "linear")
    order = int(params.get("order", 3))
    df_result = df.copy()
    num_cols = df_result.select_dtypes(include=[np.number]).columns.tolist()
    filled = 0

    for col in num_cols:
        missing_mask = df_result[col].isnull()
        if not missing_mask.any():
            continue
        before = int(missing_mask.sum())
        if method == "locf":
            df_result[col] = df_result[col].ffill().bfill()
        elif method == "arima":
            try:
                from statsmodels.tsa.arima.model import ARIMA
                series = df_result[col].copy()
                for i in series[missing_mask].index:
                    window = series.dropna().iloc[-50:] if len(series.dropna()) >= 4 else series.dropna()
                    if len(window) < 4:
                        series[i] = series.dropna().mean()
                        continue
                    try:
                        model = ARIMA(window, order=(1, 0, 0))
                        res = model.fit()
                        series[i] = res.forecast(steps=1).iloc[0]
                    except Exception:
                        series[i] = window.mean()
                df_result[col] = series
            except ImportError:
                df_result[col] = df_result[col].interpolate(method="linear").ffill().bfill()
        elif method == "spline":
            df_result[col] = df_result[col].interpolate(method="spline", order=order).ffill().bfill()
        else:
            try:
                df_result[col] = df_result[col].interpolate(method=method).ffill().bfill()
            except Exception:
                df_result[col] = df_result[col].interpolate(method="linear").ffill().bfill()
        filled += before

    metadata = {"method": method, "total_filled": filled}
    return df_result, metadata
