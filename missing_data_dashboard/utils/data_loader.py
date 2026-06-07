"""
Data loading utilities: CSV/Excel upload and built-in demo datasets.
"""
import pandas as pd
import numpy as np
import streamlit as st
from typing import Optional


def load_uploaded_file(uploaded_file) -> Optional[pd.DataFrame]:
    """Load CSV or Excel file from a Streamlit UploadedFile object."""
    if uploaded_file is None:
        return None
    try:
        name = uploaded_file.name.lower()
        if name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)
        else:
            st.error("Desteklenmeyen dosya formatı. CSV veya Excel (.xlsx) yükleyin.")
            return None
        return df
    except Exception as exc:
        st.error(f"Dosya yüklenirken hata oluştu: {exc}")
        return None


def load_demo_data(name: str) -> pd.DataFrame:
    """Return a built-in demo DataFrame with artificial missing values."""
    np.random.seed(42)
    if name in ("iris_missing", "iris"):
        from sklearn.datasets import load_iris
        iris = load_iris(as_frame=False)
        df = pd.DataFrame(iris.data, columns=[c.replace(" (cm)", "") for c in iris.feature_names])
        species_map = {0: "setosa", 1: "versicolor", 2: "virginica"}
        df["species"] = [species_map[t] for t in iris.target]
        # Apply ~20 % MCAR on numeric columns
        for col in df.columns[:4]:
            mask = np.random.random(len(df)) < 0.20
            df.loc[mask, col] = np.nan
        return df

    elif name in ("boston_missing", "housing"):
        from sklearn.datasets import fetch_california_housing
        housing = fetch_california_housing(as_frame=False)
        df = pd.DataFrame(housing.data[:500], columns=housing.feature_names)
        df["MedHouseVal"] = housing.target[:500]
        # Apply ~15 % MAR on feature columns (dependent on target quartile)
        q30 = df["MedHouseVal"].quantile(0.30)
        for col in df.columns[:-1]:
            mask = (df["MedHouseVal"] < q30) & (np.random.random(len(df)) < 0.15)
            df.loc[mask, col] = np.nan
        return df

    return pd.DataFrame()


def get_missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return a summary DataFrame of columns that contain missing values."""
    missing_count = df.isnull().sum()
    missing_pct = (missing_count / len(df) * 100).round(2)
    dtypes = df.dtypes.astype(str)
    summary = pd.DataFrame({
        "Sütun": missing_count.index,
        "Eksik Sayı": missing_count.values,
        "Eksik %": missing_pct.values,
        "Veri Tipi": dtypes.values,
    })
    return summary[summary["Eksik Sayı"] > 0].reset_index(drop=True)
