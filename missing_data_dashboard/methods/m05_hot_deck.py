import pandas as pd
import numpy as np
import streamlit as st
from sklearn.impute import KNNImputer
from typing import Dict, Any, Tuple

METHOD_INFO = {
    "id": "05", "name": "Hot Deck Imputation", "name_tr": "Sıcak Deste Atama",
    "category": "Temel Yaklaşımlar", "assumption": "MAR",
    "description": "Eksik değer içeren her gözlem için gözlemlenen değişkenler açısından en benzer donörler bulunur ve donörün değeri atanır (KNN tabanlı).",
    "pros": ["Gerçek gözlenen değerleri kullanır", "Dağılım şeklini korur"],
    "cons": ["Büyük veri setlerinde yavaş", "Donör seçim yöntemi önemli"],
    "reference": "Andridge & Little (2010), Int Stat Rev",
    "complexity": "Orta", "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
}
DEFAULT_PARAMS: Dict[str, Any] = {"n_neighbors": 5, "weights": "uniform"}


def get_params_ui() -> Dict[str, Any]:
    n_neighbors = st.slider("Komşu sayısı (k)", 1, 20, 5)
    weights = st.selectbox("Ağırlıklandırma", ["uniform", "distance"], index=0)
    return {"n_neighbors": n_neighbors, "weights": weights}


def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    k = int(params.get("n_neighbors", 5))
    weights = params.get("weights", "uniform")

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

    df_result = df.copy()
    filled = 0

    if num_cols:
        imputer = KNNImputer(n_neighbors=k, weights=weights)
        before = df_result[num_cols].isnull().sum().sum()
        df_result[num_cols] = imputer.fit_transform(df_result[num_cols])
        filled += int(before)

    # Categorical: mode of k nearest numeric neighbours
    if cat_cols and num_cols:
        from sklearn.neighbors import NearestNeighbors
        num_data = df[num_cols].fillna(df[num_cols].median())
        nn = NearestNeighbors(n_neighbors=k + 1).fit(num_data)
        for col in cat_cols:
            missing_mask = df_result[col].isnull()
            if not missing_mask.any():
                continue
            distances, indices = nn.kneighbors(num_data[missing_mask])
            for i, (row_idx, nbr_indices) in enumerate(
                zip(df_result[missing_mask].index, indices)
            ):
                donors = df.iloc[nbr_indices][col].dropna()
                if len(donors) > 0:
                    df_result.loc[row_idx, col] = donors.mode().iloc[0]
            filled += int(missing_mask.sum())

    metadata = {
        "n_neighbors": k,
        "weights": weights,
        "total_filled": filled,
    }
    return df_result, metadata
