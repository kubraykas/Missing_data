import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "22", "name": "MICE (Chained Equations)", "name_tr": "Zincirlenmiş Denklemlerle Çoklu Atama",
    "category": "Çoklu Atama ve EM Ailesi", "assumption": "MAR",
    "description": "Her değişken için ayrı bir imputation modeli kurulur ve döngüsel olarak birbirini besler. miceforest, Random Forest tabanlı MICE uygular.",
    "pros": ["Esnek değişken türleri", "Uygulamada altın standart"],
    "cons": ["Yavaş", "Koşullu tutarlılık garantisi yok"],
    "reference": "van Buuren & Groothuis-Oudshoorn (2011), J Stat Softw",
    "complexity": "Yüksek", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"M": 5, "max_iter": 5, "random_seed": 42}


def get_params_ui() -> Dict[str, Any]:
    M = st.slider("M (imputed veri seti sayısı)", 1, 20, 5)
    max_iter = st.slider("max_iter (çevrim sayısı)", 1, 20, 5)
    random_seed = st.number_input("Rastgele tohum", value=42, step=1)
    return {"M": M, "max_iter": max_iter, "random_seed": int(random_seed)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    M = int(params.get("M", 5))
    max_iter = int(params.get("max_iter", 5))
    seed = int(params.get("random_seed", 42))

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df_result = df.copy()
    method_used = "miceforest"

    try:
        import miceforest as mf
        df_num = df[num_cols].copy()
        kernel = mf.ImputationKernel(df_num, datasets=M, random_state=seed)
        kernel.mice(max_iter)
        # Average the M datasets
        imputed_list = [kernel.complete_data(k) for k in range(M)]
        pooled = sum(d.values for d in imputed_list) / M
        df_result[num_cols] = pooled

    except ImportError:
        method_used = "sklearn IterativeImputer (miceforest not available)"
        from sklearn.experimental import enable_iterative_imputer  # noqa: F401
        from sklearn.impute import IterativeImputer
        from sklearn.linear_model import BayesianRidge
        datasets = []
        for m in range(M):
            imp = IterativeImputer(
                estimator=BayesianRidge(), max_iter=max_iter,
                sample_posterior=True, random_state=seed + m
            )
            datasets.append(imp.fit_transform(df[num_cols]))
        df_result[num_cols] = np.stack(datasets).mean(axis=0)

    except Exception as e:
        method_used = f"Fallback mean imputer (error: {e})"
        df_result[num_cols] = df[num_cols].fillna(df[num_cols].mean())

    metadata = {
        "M": M, "max_iter": max_iter, "method_used": method_used,
        "total_filled": int(df[num_cols].isnull().sum().sum()),
    }
    return df_result, metadata
