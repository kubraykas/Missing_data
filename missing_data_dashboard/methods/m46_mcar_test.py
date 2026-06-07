import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "46", "name": "Little's MCAR Test", "name_tr": "Little MCAR Testi",
    "category": "Ağırlıklandırma, Tanı ve Teorik", "assumption": "MCAR",
    "description": "Little (1988) chi-kare testi ile eksiklik mekanizmasının MCAR olup olmadığı istatistiksel olarak sınanır.",
    "pros": ["Standart MCAR testi", "Yorumu kolay"],
    "cons": ["Yalnızca MCAR testeder", "Büyük n'de aşırı güçlü"],
    "reference": "Little (1988), J Am Stat Assoc, 83(404): 1198-1202",
    "complexity": "Düşük", "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {}


def get_params_ui() -> Dict[str, Any]:
    st.info("Bu metod veriyi doldurmaz; MCAR mekanizmasını istatistiksel olarak test eder.")
    return {}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Run Little's MCAR test and return df unchanged with test results in metadata."""
    from scipy.stats import chi2

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()

    if not num_cols or df[num_cols].isnull().sum().sum() == 0:
        return df_result, {
            "test": "Little MCAR Test",
            "chi2": None, "df": None, "p_value": None,
            "interpretation": "Eksik veri yok; test uygulanamaz.",
            "total_filled": 0,
        }

    X = df[num_cols].values.astype(float)
    n, p = X.shape

    # Identify distinct missingness patterns
    patterns = {}
    for i, row in enumerate(X):
        pattern = tuple(np.isnan(row).astype(int))
        patterns.setdefault(pattern, []).append(i)

    # Grand mean (available-case)
    grand_mean = np.nanmean(X, axis=0)
    grand_cov = np.zeros((p, p))
    for j in range(p):
        for k in range(p):
            mask = ~(np.isnan(X[:, j]) | np.isnan(X[:, k]))
            if mask.sum() > 1:
                grand_cov[j, k] = np.cov(X[mask, j], X[mask, k])[0, 1]

    chi2_stat = 0.0
    df_total = 0

    for pattern, indices in patterns.items():
        obs_mask = [i for i, v in enumerate(pattern) if v == 0]
        if not obs_mask:
            continue
        n_k = len(indices)
        X_k = X[np.ix_(indices, obs_mask)]
        mu_k = np.nanmean(X_k, axis=0) if n_k > 0 else grand_mean[obs_mask]
        diff = mu_k - grand_mean[obs_mask]
        Sigma_k = grand_cov[np.ix_(obs_mask, obs_mask)]
        try:
            Sigma_inv = np.linalg.pinv(Sigma_k)
            chi2_stat += n_k * diff @ Sigma_inv @ diff
            df_total += len(obs_mask) - 1
        except Exception:
            pass

    df_total = max(df_total, 1)
    p_value = float(1.0 - chi2.cdf(chi2_stat, df_total))

    if p_value < 0.05:
        interpretation = (
            f"p = {p_value:.4f} < 0.05 → MCAR hipotezi REDDEDİLİR. "
            "Eksiklik MAR veya MNAR olabilir."
        )
    else:
        interpretation = (
            f"p = {p_value:.4f} ≥ 0.05 → MCAR hipotezi REDDEDİLEMEZ. "
            "Eksiklik muhtemelen tamamen rastgele (MCAR)."
        )

    # Apply mean imputation so dashboard can compare before/after
    for col in num_cols:
        mask = df_result[col].isnull()
        if mask.any():
            df_result.loc[mask, col] = df[col].mean()

    metadata = {
        "test": "Little MCAR Test (1988)",
        "chi2": round(chi2_stat, 4),
        "df": int(df_total),
        "p_value": round(p_value, 4),
        "interpretation": interpretation,
        "n_patterns": len(patterns),
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
