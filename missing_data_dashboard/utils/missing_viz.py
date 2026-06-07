"""
Visualisation helpers for missing-data patterns using Plotly.
Returns go.Figure objects (no Streamlit dependency).
"""
import pandas as pd
import numpy as np
import plotly.graph_objects as go


def render_missing_bar(df: pd.DataFrame) -> go.Figure:
    """Bar chart of per-column missingness rates (sorted descending)."""
    missing_pct = (df.isnull().sum() / len(df) * 100).sort_values(ascending=False)
    missing_pct = missing_pct[missing_pct > 0]
    if missing_pct.empty:
        fig = go.Figure()
        fig.update_layout(
            title="Bu veri setinde eksik değer bulunmamaktadır.",
            height=380,
        )
        return fig
    fig = go.Figure(go.Bar(
        x=missing_pct.index.tolist(),
        y=missing_pct.values.tolist(),
        marker_color="#e74c3c",
        text=[f"{v:.1f}%" for v in missing_pct.values],
        textposition="auto",
    ))
    fig.update_layout(
        title="Sütun Bazında Eksiklik Oranları (%)",
        xaxis_title="Sütun",
        yaxis_title="Eksiklik Oranı (%)",
        height=380,
        showlegend=False,
        plot_bgcolor="white",
    )
    return fig


def render_missing_matrix(df: pd.DataFrame) -> go.Figure:
    """Heatmap matrix: green = present, red = missing. Samples up to 500 rows for speed."""
    sample = df.copy()
    if len(sample) > 500:
        sample = sample.sample(500, random_state=42)
    matrix = sample.isnull().astype(int)
    fig = go.Figure(go.Heatmap(
        z=matrix.values.T.tolist(),
        x=list(range(len(matrix))),
        y=matrix.columns.tolist(),
        colorscale=[[0, "#2ecc71"], [1, "#e74c3c"]],
        showscale=True,
        colorbar=dict(tickvals=[0, 1], ticktext=["Mevcut", "Eksik"]),
        zmin=0,
        zmax=1,
    ))
    fig.update_layout(
        title=f"Eksiklik Matrisi – {len(matrix)} satır örneği (Kırmızı = Eksik, Yeşil = Mevcut)",
        xaxis_title="Gözlem İndeksi",
        yaxis_title="Sütun",
        height=480,
    )
    return fig


def render_missing_heatmap(df: pd.DataFrame) -> go.Figure:
    """Correlation heatmap between missingness indicators."""
    indicator = df.isnull().astype(int)
    cols_with_missing = indicator.columns[indicator.sum() > 0].tolist()
    if len(cols_with_missing) < 2:
        fig = go.Figure()
        fig.update_layout(
            title="Korelasyon hesabı için en az 2 sütunda eksiklik gereklidir.",
            height=480,
        )
        return fig
    corr = indicator[cols_with_missing].corr().round(2)
    fig = go.Figure(go.Heatmap(
        z=corr.values.tolist(),
        x=corr.columns.tolist(),
        y=corr.columns.tolist(),
        colorscale="RdBu",
        zmid=0,
        zmin=-1,
        zmax=1,
        text=corr.values.tolist(),
        texttemplate="%{text}",
        showscale=True,
    ))
    fig.update_layout(
        title="Eksiklik Korelasyon Isı Haritası",
        height=480,
    )
    return fig


def render_data_correlation(df: pd.DataFrame) -> go.Figure:
    """Pearson correlation heatmap — literature standard (full matrix with annotations)."""
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(num_cols) < 2:
        fig = go.Figure()
        fig.update_layout(
            title="Korelasyon için en az 2 sayısal sütun gereklidir.",
            height=500,
        )
        return fig

    corr = df[num_cols].corr(method="pearson").round(2)
    n = len(num_cols)
    z = corr.values.tolist()
    text = [[f"{corr.iloc[i, j]:.2f}" for j in range(n)] for i in range(n)]

    fig = go.Figure(go.Heatmap(
        z=z,
        x=num_cols,
        y=num_cols,
        colorscale=[
            [0.0,  "#d73027"],
            [0.25, "#f46d43"],
            [0.45, "#fdae61"],
            [0.5,  "#ffffff"],
            [0.55, "#abd9e9"],
            [0.75, "#74add1"],
            [1.0,  "#4575b4"],
        ],
        zmid=0,
        zmin=-1,
        zmax=1,
        text=text,
        texttemplate="<b>%{text}</b>",
        textfont={"size": max(8, min(13, int(130 / n)))},
        showscale=True,
        colorbar=dict(
            title=dict(text="Pearson r", side="right"),
            tickvals=[-1, -0.5, 0, 0.5, 1],
            ticktext=["-1", "-0.5", "0", "0.5", "1"],
            thickness=15,
        ),
        hoverongaps=False,
        hovertemplate="%{y} × %{x}<br>r = %{z:.3f}<extra></extra>",
    ))

    height = max(520, min(1000, 60 * n + 120))
    fig.update_layout(
        title=dict(
            text=f"Korelasyon Isı Haritası — {n} sayısal değişken (Pearson)",
            font=dict(size=15),
        ),
        xaxis=dict(tickangle=-45, side="bottom", tickfont=dict(size=11)),
        yaxis=dict(autorange="reversed", tickfont=dict(size=11)),
        height=height,
        margin=dict(l=130, r=80, t=70, b=130),
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    return fig
