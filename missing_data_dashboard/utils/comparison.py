"""
Before/after comparison renderers: tables, distributions, and correlation matrices.
"""
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from typing import List


def _highlight_missing(val):
    return "background-color: #ffcccc" if pd.isnull(val) else ""


def _highlight_imputed(original: pd.DataFrame, imputed: pd.DataFrame):
    """Return a Styler that colours imputed cells blue."""
    was_missing = original.isnull()
    styles = pd.DataFrame("", index=imputed.index, columns=imputed.columns)
    for col in imputed.columns:
        if col in was_missing.columns:
            styles.loc[was_missing[col], col] = "background-color: #cce5ff"
    return styles


def render_comparison(original: pd.DataFrame, result: pd.DataFrame) -> None:
    """Side-by-side view of original (red=missing) and imputed (blue=filled) data."""
    col1, col2 = st.columns(2)
    n = min(50, len(original))
    with col1:
        st.markdown("**Orijinal Veri** (kırmızı = eksik)")
        styled_orig = original.head(n).style.applymap(_highlight_missing)
        st.dataframe(styled_orig, use_container_width=True, height=350)
    with col2:
        st.markdown("**Doldurulmuş Veri** (mavi = atanan)")
        try:
            style_df = _highlight_imputed(original.head(n), result.head(n))
            styled_res = result.head(n).style.apply(lambda _: style_df, axis=None)
            st.dataframe(styled_res, use_container_width=True, height=350)
        except Exception:
            st.dataframe(result.head(n), use_container_width=True, height=350)


def render_distribution_comparison(
    original: pd.DataFrame,
    result: pd.DataFrame,
    num_cols: List[str],
) -> None:
    """Overlapping histograms and box plots for each numeric column."""
    cols_to_plot = [c for c in num_cols if c in result.columns][:8]  # cap at 8
    if not cols_to_plot:
        st.info("Karşılaştırmak için sayısal sütun bulunamadı.")
        return
    for col in cols_to_plot:
        fig = make_subplots(rows=1, cols=2, subplot_titles=["Histogram", "Box Plot"])
        orig_vals = original[col].dropna()
        res_vals = result[col].dropna()
        # Histogram
        fig.add_trace(go.Histogram(
            x=orig_vals, name="Orijinal", opacity=0.55,
            marker_color="#e74c3c", nbinsx=30,
        ), row=1, col=1)
        fig.add_trace(go.Histogram(
            x=res_vals, name="Doldurulmuş", opacity=0.55,
            marker_color="#3498db", nbinsx=30,
        ), row=1, col=1)
        # Box plot
        fig.add_trace(go.Box(y=orig_vals, name="Orijinal", marker_color="#e74c3c"), row=1, col=2)
        fig.add_trace(go.Box(y=res_vals, name="Doldurulmuş", marker_color="#3498db"), row=1, col=2)
        fig.update_layout(
            title_text=f"Dağılım Karşılaştırması — {col}",
            barmode="overlay",
            height=350,
            showlegend=True,
        )
        st.plotly_chart(fig, use_container_width=True)


def render_correlation_comparison(
    original: pd.DataFrame,
    result: pd.DataFrame,
    num_cols: List[str],
) -> None:
    """Show original vs imputed correlation heatmaps plus their delta."""
    cols = [c for c in num_cols if c in result.columns]
    if len(cols) < 2:
        st.info("Korelasyon karşılaştırması için en az 2 sayısal sütun gereklidir.")
        return
    corr_orig = original[cols].corr().round(3)
    corr_res = result[cols].corr().round(3)
    delta = (corr_res - corr_orig).round(3)

    col1, col2, col3 = st.columns(3)
    for title, matrix, container in [
        ("Orijinal Korelasyon", corr_orig, col1),
        ("Doldurulmuş Korelasyon", corr_res, col2),
        ("Delta (Fark)", delta, col3),
    ]:
        fig = go.Figure(go.Heatmap(
            z=matrix.values,
            x=matrix.columns.tolist(),
            y=matrix.columns.tolist(),
            colorscale="RdBu",
            zmid=0,
            zmin=-1,
            zmax=1,
            text=matrix.values,
            texttemplate="%{text}",
            showscale=True,
        ))
        fig.update_layout(title=title, height=350)
        with container:
            st.plotly_chart(fig, use_container_width=True)
