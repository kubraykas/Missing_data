import pandas as pd
import numpy as np
import streamlit as st
from sklearn.linear_model import LogisticRegression
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.preprocessing import LabelEncoder
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "24", "name": "Logistic Regression with Missing Data",
    "name_tr": "Eksik Verili Lojistik Regresyon",
    "category": "Regresyon Tabanlı Modeller", "assumption": "MAR",
    "description": "İkili kategorik hedef değişken için lojistik regresyon, eksik bağımsız değişkenler EM ile doldurulduktan sonra tahmin edilir.",
    "pros": ["Kategorik sonuçlar için uygun", "Geniş uygulama alanı"],
    "cons": ["Küçük örneklemde ayrıştırma sorunu"],
    "reference": "Ibrahim (1990), J Am Stat Assoc",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"target_col": "", "max_iter_em": 10, "C": 1.0}


def get_params_ui() -> Dict[str, Any]:
    target_col = st.text_input("Hedef kategorik sütun", value="",
                               help="Boş bırakılırsa ilk kategorik sütun seçilir")
    max_iter_em = st.slider("EM iterasyon sayısı", 5, 50, 10)
    C = st.slider("Düzenlileştirme (C)", 0.01, 10.0, 1.0, 0.01)
    return {"target_col": target_col.strip(), "max_iter_em": max_iter_em, "C": float(C)}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    target_col = params.get("target_col", "").strip()
    max_iter_em = int(params.get("max_iter_em", 10))
    C = float(params.get("C", 1.0))

    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    if not target_col or target_col not in df.columns:
        target_col = cat_cols[0] if cat_cols else (num_cols[-1] if num_cols else None)

    if target_col is None:
        return df.copy(), {"error": "No suitable target column"}

    df_result = df.copy()
    feature_cols = [c for c in num_cols if c != target_col]

    # Step 1: Impute missing numeric covariates
    if feature_cols:
        imp = IterativeImputer(max_iter=max_iter_em, random_state=42)
        df_result[feature_cols] = imp.fit_transform(df_result[feature_cols])

    # Step 2: Impute missing categoricals using mode
    for col in cat_cols:
        if col == target_col:
            continue
        mask = df_result[col].isnull()
        if mask.any():
            mode_val = df_result[col].mode()
            df_result.loc[mask, col] = mode_val.iloc[0] if len(mode_val) > 0 else "Unknown"

    # Step 3: Encode target and predict missing values
    target_missing = df_result[target_col].isnull()
    if target_missing.any() and feature_cols:
        le = LabelEncoder()
        train_mask = ~target_missing
        y_train = le.fit_transform(df_result.loc[train_mask, target_col].astype(str))
        X_train = df_result.loc[train_mask, feature_cols].values
        X_pred = df_result.loc[target_missing, feature_cols].values
        try:
            clf = LogisticRegression(C=C, max_iter=1000, random_state=42)
            clf.fit(X_train, y_train)
            preds = le.inverse_transform(clf.predict(X_pred))
            df_result.loc[target_missing, target_col] = preds
        except Exception:
            pass

    metadata = {
        "target_column": target_col,
        "C": C,
        "total_filled": int(df.isnull().sum().sum()),
    }
    return df_result, metadata
