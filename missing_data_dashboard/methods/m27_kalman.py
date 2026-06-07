import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "27", "name": "Kalman Filter", "name_tr": "Kalman Filtresi",
    "category": "Zaman Serisi ve Uzamsal", "assumption": "MAR",
    "description": "Durum-uzay modeli çerçevesinde Kalman filtresi ve düzleyici, eksik gözlemler için optimal doğrusal tahmin ve belirsizlik bantları üretir.",
    "pros": ["Optimal doğrusal tahmin", "Belirsizlik bantları verir", "Dinamik sistemler için ideal"],
    "cons": ["Doğrusal ve Gaussyen varsayım", "Model spesifikasyonu gerekir"],
    "reference": "Kalman (1960), J Basic Eng; Shumway & Stoffer (2017)",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"target_col": "", "transition_var": 1.0, "observation_var": 1.0}


def get_params_ui() -> Dict[str, Any]:
    target_col = st.text_input("Zaman serisi sütunu (boş → ilk sayısal sütun)",
                               help="Kalman filtresi tek değişkene uygulanır")
    transition_var = st.slider("Geçiş gürültüsü varyansı (Q)", 0.01, 10.0, 1.0, 0.01)
    observation_var = st.slider("Gözlem gürültüsü varyansı (R)", 0.01, 10.0, 1.0, 0.01)
    return {
        "target_col": target_col.strip(),
        "transition_var": float(transition_var),
        "observation_var": float(observation_var),
    }


def _kalman_smooth(y: np.ndarray, Q: float, R: float) -> np.ndarray:
    """Simple scalar Kalman smoother (random walk + noise)."""
    n = len(y)
    obs_mask = ~np.isnan(y)

    # Forward pass
    x_filt = np.zeros(n)
    P_filt = np.zeros(n)
    x_pred = np.zeros(n)
    P_pred = np.zeros(n)

    x_filt[0] = np.nanmean(y)
    P_filt[0] = 1.0

    for t in range(1, n):
        x_pred[t] = x_filt[t - 1]
        P_pred[t] = P_filt[t - 1] + Q
        if obs_mask[t]:
            K = P_pred[t] / (P_pred[t] + R)
            x_filt[t] = x_pred[t] + K * (y[t] - x_pred[t])
            P_filt[t] = (1 - K) * P_pred[t]
        else:
            x_filt[t] = x_pred[t]
            P_filt[t] = P_pred[t]

    # Backward pass (smoother)
    x_smooth = x_filt.copy()
    for t in range(n - 2, -1, -1):
        if P_pred[t + 1] > 0:
            G = P_filt[t] / P_pred[t + 1]
            x_smooth[t] = x_filt[t] + G * (x_smooth[t + 1] - x_pred[t + 1])

    return x_smooth


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    target_col = params.get("target_col", "").strip()
    Q = float(params.get("transition_var", 1.0))
    R = float(params.get("observation_var", 1.0))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    if not num_cols:
        return df_result, {"total_filled": 0}

    if not target_col or target_col not in num_cols:
        target_col = num_cols[0]

    y = df[target_col].values.astype(float)
    missing_mask = np.isnan(y)
    filled = int(missing_mask.sum())

    try:
        from statsmodels.tsa.statespace.structural import UnobservedComponents
        series = pd.Series(y)
        model = UnobservedComponents(series, "local level")
        res = model.fit(disp=False)
        smoothed = res.smoother_results.smoothed_state[0]
        y_imp = y.copy()
        y_imp[missing_mask] = smoothed[missing_mask]
        method_used = "statsmodels UnobservedComponents"
    except Exception:
        y_imp = _kalman_smooth(y, Q, R)
        y_imp_full = y.copy()
        y_imp_full[missing_mask] = y_imp[missing_mask]
        y_imp = y_imp_full
        method_used = "Scalar Kalman Smoother (fallback)"

    df_result[target_col] = y_imp

    metadata = {
        "target_col": target_col, "Q": Q, "R": R,
        "method_used": method_used, "total_filled": filled,
    }
    return df_result, metadata
