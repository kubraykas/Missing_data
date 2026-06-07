import pandas as pd
import numpy as np
import streamlit as st
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "08", "name": "Multiple Imputation (MI)", "name_tr": "Çoklu Atama",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "M tamamlanmış veri seti üretilir, her biri analiz edilir ve Rubin kurallarıyla birleştirilir.",
    "pros": ["Belirsizliği doğru aktarır", "MAR altında yansızsız", "Altın standart"],
    "cons": ["Hesaplama yoğun", "Birleştirme karmaşıklığı"],
    "reference": "Rubin (1987), Multiple Imputation; Little & Rubin (2020)",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"M": 5, "max_iter": 10, "random_seed": 42}


def get_params_ui() -> Dict[str, Any]:
    M = st.slider("M (imputation sayısı)", 2, 20, 5,
                  help="Üretilecek tamamlanmış veri seti sayısı")
    max_iter = st.slider("max_iter (EM iterasyonu)", 5, 50, 10)
    random_seed = st.number_input("Rastgele tohum", value=42, step=1)
    return {"M": M, "max_iter": max_iter, "random_seed": int(random_seed)}


def _rubin_pool(estimates: list, variances: list):
    """Apply Rubin's (1987) combining rules."""
    M = len(estimates)
    Q_bar = np.mean(estimates)
    W_bar = np.mean(variances)                                    # within-imputation variance
    B = np.var(estimates, ddof=1) if M > 1 else 0.0             # between-imputation variance
    T_total = W_bar + (1 + 1 / M) * B                            # total variance
    return Q_bar, W_bar, B, T_total


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    M = int(params.get("M", 5))
    max_iter = int(params.get("max_iter", 10))
    seed = int(params.get("random_seed", 42))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

    # Encode categoricals
    df_num = df[num_cols].copy()

    imputed_datasets = []
    for m in range(M):
        imp = IterativeImputer(
            estimator=BayesianRidge(),
            max_iter=max_iter,
            sample_posterior=True,
            random_state=seed + m,
        )
        arr = imp.fit_transform(df_num)
        imputed_datasets.append(arr)

    # Pool: column-wise mean across M datasets (Rubin's pooled mean)
    stacked = np.stack(imputed_datasets, axis=0)  # (M, n, p)
    pooled_arr = stacked.mean(axis=0)

    df_result = df.copy()
    df_result[num_cols] = pooled_arr

    # Rubin diagnostics for the first numeric column that has missing values
    rubin_info = {}
    for i, col in enumerate(num_cols):
        missing_mask = df[col].isnull()
        if missing_mask.any():
            col_estimates = [stacked[m, :, i][missing_mask.values].mean() for m in range(M)]
            col_variances = [stacked[m, :, i][missing_mask.values].var() for m in range(M)]
            Q_bar, W_bar, B, T = _rubin_pool(col_estimates, col_variances)
            rubin_info[col] = {"Q_bar": round(Q_bar, 4), "W_bar": round(W_bar, 4),
                               "B": round(B, 4), "T_total": round(T, 4)}
            break  # show for one column as example

    metadata = {
        "M": M, "max_iter": max_iter,
        "total_filled": int(df[num_cols].isnull().sum().sum()),
        "rubin_example": rubin_info,
    }
    return df_result, metadata
