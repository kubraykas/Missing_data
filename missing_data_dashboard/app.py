"""
Eksik Veri Analizi Dashboard
Doktora Düzeyi — 49 Yöntem
"""
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Eksik Veri Analizi Dashboard",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------- #
# Lazy imports (avoid slowing initial load)
# --------------------------------------------------------------------------- #
from methods import METHODS_REGISTRY  # noqa: E402
from utils.data_loader import load_uploaded_file, load_demo_data, get_missing_summary
from utils.missing_viz import render_missing_bar, render_missing_matrix, render_missing_heatmap
from utils.comparison import render_comparison, render_distribution_comparison, render_correlation_comparison
from utils.statistics import compute_stats_summary, compute_metric_cards
from utils.diagnostics import little_mcar_test
from utils.export import get_csv_download, get_excel_download, get_report_download
from utils.recommender import recommend_methods, build_recommendation_table


# --------------------------------------------------------------------------- #
# Session state
# --------------------------------------------------------------------------- #
def init_session_state():
    defaults = {
        "df": None,
        "selected_method": None,
        "result_df": None,
        "result_metadata": None,
        "result_info": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# --------------------------------------------------------------------------- #
# Sidebar category definitions
# --------------------------------------------------------------------------- #
CATEGORIES = [
    {
        "label": "Temel Yaklaşımlar",
        "ids": ["01", "02", "03", "04", "05", "06", "07"],
    },
    {
        "label": "Çoklu Atama ve EM Ailesi",
        "ids": ["08", "09", "10", "11", "12", "13", "14",
                "15", "16", "17", "18", "19", "20", "21", "22"],
    },
    {
        "label": "Regresyon Tabanlı Modeller",
        "ids": ["23", "24"],
    },
    {
        "label": "Zaman Serisi ve Uzamsal",
        "ids": ["25", "26", "27"],
    },
    {
        "label": "Sağlamlık ve Ölçüm Modelleri",
        "ids": ["28", "29", "30", "31", "32", "33"],
    },
    {
        "label": "MNAR ve Duyarlılık",
        "ids": ["34", "35", "36", "37", "38"],
    },
    {
        "label": "Ağırlıklandırma, Tanı ve Teorik",
        "ids": ["39", "40", "41", "42", "43", "44", "45", "46", "47", "48", "49"],
    },
]


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
def render_sidebar():
    with st.sidebar:
        st.markdown("## Eksik Veri Analizi")
        st.markdown("### Doktora Düzeyi Dashboard")
        st.divider()

        # Demo data buttons
        st.markdown("**Demo Verisi Yükle**")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Iris", use_container_width=True):
                st.session_state["df"] = load_demo_data("iris")
                st.session_state["result_df"] = None
                st.session_state["result_metadata"] = None
        with col2:
            if st.button("Housing", use_container_width=True):
                st.session_state["df"] = load_demo_data("housing")
                st.session_state["result_df"] = None
                st.session_state["result_metadata"] = None

        st.divider()

        # File uploader
        uploaded = st.file_uploader(
            "Veri Yükle (CSV / Excel)",
            type=["csv", "xlsx", "xls"],
            label_visibility="visible",
        )
        if uploaded is not None:
            df_loaded, msg = load_uploaded_file(uploaded)
            if df_loaded is not None:
                st.session_state["df"] = df_loaded
                st.session_state["result_df"] = None
                st.session_state["result_metadata"] = None
                st.success(msg)
            else:
                st.error(msg)

        # Data info
        if isinstance(st.session_state["df"], pd.DataFrame):
            df = st.session_state["df"]
            st.divider()
            st.markdown("**Veri Bilgisi**")
            st.markdown(f"- Satır: **{df.shape[0]}** | Sütun: **{df.shape[1]}**")
            total_missing = int(df.isnull().sum().sum())
            pct_missing = round(100 * total_missing / df.size, 2) if df.size > 0 else 0
            st.markdown(f"- Eksik: **{total_missing}** (%{pct_missing})")

        st.divider()

        # Method selection
        st.markdown("**Yöntem Seç**")
        for cat in CATEGORIES:
            with st.expander(cat["label"], expanded=False):
                for mid in cat["ids"]:
                    module = METHODS_REGISTRY.get(mid)
                    if module is None:
                        continue
                    info = module.METHOD_INFO
                    btn_label = f"M{mid}: {info['name_tr']}"
                    if st.button(btn_label, key=f"btn_{mid}", use_container_width=True):
                        st.session_state["selected_method"] = mid
                        st.session_state["result_df"] = None
                        st.session_state["result_metadata"] = None


# --------------------------------------------------------------------------- #
# Helper: highlight missing cells in dataframe
# --------------------------------------------------------------------------- #
def _highlight_missing(df: pd.DataFrame):
    def red_if_nan(val):
        return "background-color: #ffcccc; color: #cc0000;" if pd.isnull(val) else ""
    return df.style.map(red_if_nan)


# --------------------------------------------------------------------------- #
# Tab 1: Data Preview
# --------------------------------------------------------------------------- #
def render_tab_preview(df: pd.DataFrame):
    st.subheader("Veri Önizleme")

    # Show first 50 rows with missing highlighted
    st.markdown("**İlk 50 Satır** (kırmızı = eksik)")
    preview = df.head(50)
    try:
        st.dataframe(_highlight_missing(preview), use_container_width=True, height=300)
    except Exception:
        st.dataframe(preview, use_container_width=True, height=300)

    st.divider()

    # Missing summary table
    summary = get_missing_summary(df)
    if summary.empty:
        st.success("Veri setinde eksik değer bulunmuyor.")
    else:
        st.markdown("**Eksik Değer Özeti**")
        st.dataframe(summary, use_container_width=True)

    st.divider()

    # Missing visualizations
    viz_tabs = st.tabs(["Çubuk Grafik", "Matris", "Isı Haritası"])
    with viz_tabs[0]:
        fig_bar = render_missing_bar(df)
        if fig_bar:
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Eksik değer içeren sütun yok.")
    with viz_tabs[1]:
        fig_mat = render_missing_matrix(df)
        if fig_mat:
            st.plotly_chart(fig_mat, use_container_width=True)
        else:
            st.info("Eksik değer içeren sütun yok.")
    with viz_tabs[2]:
        fig_heat = render_missing_heatmap(df)
        if fig_heat:
            st.plotly_chart(fig_heat, use_container_width=True)
        else:
            st.info("Eksik değer içeren sütun yok.")

    st.divider()

    # Little's MCAR test
    st.markdown("**Little MCAR Testi**")
    if df.select_dtypes(include=[np.number]).isnull().sum().sum() > 0:
        with st.spinner("Little MCAR testi hesaplanıyor..."):
            try:
                mcar = little_mcar_test(df)
                col1, col2, col3 = st.columns(3)
                col1.metric("χ²", str(round(mcar["chi2"], 3)))
                col2.metric("Serbestlik Derecesi", str(mcar["df"]))
                col3.metric("p-değeri", str(round(mcar["p_value"], 4)))
                st.info(mcar["interpretation"])
            except Exception as e:
                st.warning(f"MCAR testi hesaplanamadı: {e}")
    else:
        st.info("Sayısal eksik değer yok; MCAR testi uygulanamaz.")


# --------------------------------------------------------------------------- #
# Tab 2: Method Application
# --------------------------------------------------------------------------- #
def render_tab_method(df: pd.DataFrame):
    st.subheader("Metod Uygulama")

    mid = st.session_state.get("selected_method")
    if mid is None:
        st.info("Lütfen sol panelden bir yöntem seçin.")
        return

    module = METHODS_REGISTRY.get(mid)
    if module is None:
        st.error(f"Yöntem {mid} bulunamadı.")
        return

    info = module.METHOD_INFO

    # Method info card
    st.info(
        f"**M{mid}: {info['name_tr']}** ({info['name']})\n\n"
        f"**Varsayım:** {info['assumption']}  |  "
        f"**Karmaşıklık:** {info['complexity']}\n\n"
        f"{info['description']}\n\n"
        f"*{info['reference']}*"
    )

    mcar_ok = "Evet" if info.get("mcar_ok") else "Hayir"
    mar_ok = "Evet" if info.get("mar_ok") else "Hayir"
    mnar_ok = "Evet" if info.get("mnar_ok") else "Hayir"
    st.markdown(f"**Uygunluk:** MCAR {mcar_ok} | MAR {mar_ok} | MNAR {mnar_ok}")

    pros = info.get("pros", [])
    cons = info.get("cons", [])
    if pros or cons:
        with st.expander("Artılar / Eksiler"):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Artılar**")
                for p in pros:
                    st.markdown(f"- {p}")
            with c2:
                st.markdown("**Eksiler**")
                for c in cons:
                    st.markdown(f"- {c}")

    st.divider()

    # Parameters UI
    with st.expander("Parametreler", expanded=True):
        try:
            params = module.get_params_ui()
        except Exception as e:
            st.error(f"Parametre UI yüklenemedi: {e}")
            params = module.DEFAULT_PARAMS.copy()

    st.divider()

    # Apply button
    if st.button("Yöntemi Uygula", type="primary", use_container_width=True):
        with st.spinner(f"M{mid} uygulanıyor..."):
            progress = st.progress(0)
            try:
                progress.progress(20)
                result_df, metadata = module.apply(df, params)
                progress.progress(100)
                st.session_state["result_df"] = result_df
                st.session_state["result_metadata"] = metadata
                st.session_state["result_info"] = info
                st.success(f"M{mid} başarıyla uygulandı. {metadata.get('total_filled', '?')} değer dolduruldu.")
            except Exception as e:
                progress.progress(100)
                st.error(f"Uygulama hatası: {e}")


# --------------------------------------------------------------------------- #
# Tab 3: Results & Comparison
# --------------------------------------------------------------------------- #
def render_tab_results(df: pd.DataFrame):
    st.subheader("Sonuçlar ve Karşılaştırma")

    result_df = st.session_state.get("result_df")
    metadata = st.session_state.get("result_metadata")

    if result_df is None:
        st.info("Henüz bir yöntem uygulanmadı. 'Metod Uygulama' sekmesine gidin.")
        return

    # Metric cards
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if num_cols:
        try:
            cards = compute_metric_cards(df, result_df, num_cols)
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Orijinal Eksik", str(cards["original_missing"]))
            c2.metric("Doldurulan", str(cards["imputed_count"]))
            c3.metric("Ortalama Değişim %", f"{cards['mean_change_pct']:.2f}%")
            c4.metric("Varyans Oranı %", f"{cards['var_ratio_pct']:.2f}%")
        except Exception:
            pass

    st.divider()

    # Metadata display
    if metadata:
        with st.expander("Metod Metadata"):
            st.json({k: v for k, v in metadata.items() if k != "total_filled"})

    # Before/after comparison
    st.markdown("### Önce / Sonra Karşılaştırma")
    try:
        render_comparison(df, result_df)
    except Exception as e:
        st.warning(f"Karşılaştırma görselleştirilemedi: {e}")

    st.divider()

    # Distribution comparison
    st.markdown("### Dağılım Karşılaştırması")
    if num_cols:
        try:
            figs = render_distribution_comparison(df, result_df, num_cols)
            for fig in figs:
                st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.warning(f"Dağılım grafiği: {e}")

    st.divider()

    # Correlation comparison
    st.markdown("### Korelasyon Karşılaştırması")
    if len(num_cols) > 1:
        try:
            fig_corr = render_correlation_comparison(df, result_df, num_cols)
            if fig_corr:
                st.plotly_chart(fig_corr, use_container_width=True)
        except Exception as e:
            st.warning(f"Korelasyon: {e}")

    st.divider()

    # Stats summary table
    st.markdown("### İstatistiksel Özet")
    if num_cols:
        try:
            stats_df = compute_stats_summary(df, result_df, num_cols)
            st.dataframe(stats_df, use_container_width=True)
        except Exception as e:
            st.warning(f"İstatistik tablosu: {e}")


# --------------------------------------------------------------------------- #
# Tab 2: Method Recommendations
# --------------------------------------------------------------------------- #
def render_tab_recommend(df: pd.DataFrame):
    st.subheader("Yontem Onerileri")
    st.markdown("Verinin yapisi ve eksiklik mekanizmasi analiz edilerek size en uygun yontemler listelenir.")

    with st.spinner("Veri analiz ediliyor..."):
        try:
            result = recommend_methods(df)
        except Exception as e:
            st.error(f"Analiz hatasi: {e}")
            return

    profile = result["profile"]
    mcar = result["mcar"]
    mechanism = result["mechanism"]
    recs = result["recommendations"]

    # --- Veri profil karti ---
    st.markdown("### Veri Profili")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Satirlar", profile["n_rows"])
    c2.metric("Sutunlar", profile["n_cols"])
    c3.metric("Sayisal Sutun", profile["n_numeric"])
    c4.metric("Kategorik Sutun", profile["n_categorical"])

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Toplam Eksik Hucre", profile["total_missing"])
    c6.metric("Genel Eksiklik Orani", f"%{profile['overall_missing_pct']}")
    c7.metric("En Fazla Eksik Sutun", f"%{profile['max_col_missing_pct']}")
    c8.metric("Eksiklik > %30 Sutun Sayisi", profile["cols_over_30pct"])

    st.divider()

    # --- Veri ozellikleri ---
    st.markdown("### Algilanan Ozellikler")
    flags = {
        "Aykiri Deger": profile["has_outliers"],
        "Zaman Serisi Yapisi": profile["has_time_structure"],
        "Gizli Faktor Yapisi": profile["has_latent_structure"],
        "Cok Degiskenli": profile["is_multivariate"],
        "Kategorik Sutun Var": profile["n_categorical"] > 0,
        "Sansur Belirtisi": profile["has_censoring_hint"],
    }
    cols = st.columns(len(flags))
    for col, (label, val) in zip(cols, flags.items()):
        col.metric(label, "Evet" if val else "Hayir")

    st.divider()

    # --- MCAR testi ve mekanizma ---
    st.markdown("### Eksiklik Mekanizmasi")
    mc1, mc2, mc3, mc4 = st.columns(4)
    mc1.metric("Mekanizma Tahmini", mechanism)
    if mcar.get("chi2") is not None:
        mc2.metric("Little chi2", round(mcar["chi2"], 3))
        mc3.metric("Serbestlik Derecesi", mcar["df"])
        mc4.metric("p-degeri", round(mcar["p_value"], 4))
    st.info(mcar.get("interpretation", ""))

    if mechanism == "MCAR":
        st.success("Eksiklik mekanizmasi MCAR: basit yontemler sapmasiz sonuc uretir.")
    elif mechanism == "MAR / MNAR":
        st.warning("Eksiklik mekanizmasi MCAR degil: coklu atama veya model tabanli yontemler tercih edilmeli.")
    else:
        st.info("Mekanizma belirlenemedi; ileri yontemler onerilir.")

    st.divider()

    # --- Sutun bazi eksiklik tablosu ---
    if profile["per_col_missing"]:
        st.markdown("### Sutun Bazli Eksiklik Oranlari")
        col_df = pd.DataFrame([
            {"Sutun": col, "Eksiklik (%)": pct,
             "Durum": "Kritik" if pct > 50 else ("Yuksek" if pct > 30 else ("Orta" if pct > 10 else "Dusuk"))}
            for col, pct in sorted(profile["per_col_missing"].items(), key=lambda x: -x[1])
        ])

        def color_durum(val):
            return {
                "Kritik": "background-color:#ffcccc",
                "Yuksek": "background-color:#ffe5cc",
                "Orta":   "background-color:#fff9cc",
                "Dusuk":  "background-color:#ccffcc",
            }.get(val, "")

        try:
            st.dataframe(col_df.style.map(color_durum, subset=["Durum"]),
                         use_container_width=True)
        except Exception:
            st.dataframe(col_df, use_container_width=True)

        st.divider()

    # --- Oneri tablosu ---
    st.markdown("### Onerilen Yontemler")
    if not recs:
        st.info("Oneri uretilecek yeterli eksik veri bulunamadi.")
        return

    rec_df = build_recommendation_table(recs, METHODS_REGISTRY)

    def color_oncelik(val):
        return {
            "Yuksek": "background-color:#ccffcc; font-weight:bold",
            "Orta":   "background-color:#fff9cc",
            "Dusuk":  "background-color:#f0f0f0; color:#888",
        }.get(val, "")

    try:
        st.dataframe(
            rec_df.style.map(color_oncelik, subset=["Oncelik"]),
            use_container_width=True,
            height=min(50 + 40 * len(rec_df), 600),
        )
    except Exception:
        st.dataframe(rec_df, use_container_width=True)

    st.divider()

    # --- Hizli gecis butonu ---
    st.markdown("### Hizli Yontem Sec")
    st.markdown("Asagidan bir yontemi secip dogrudan Metod Uygulama sekmesine gecebilirsiniz.")
    high_priority = [r for r in recs if r["oncelik"] == 1]
    if high_priority:
        cols = st.columns(min(len(high_priority), 4))
        for i, rec in enumerate(high_priority[:4]):
            mid = rec["id"]
            module = METHODS_REGISTRY.get(mid)
            if module is None:
                continue
            label = f"M{mid}: {module.METHOD_INFO['name_tr']}"
            with cols[i % 4]:
                if st.button(label, key=f"rec_btn_{mid}", use_container_width=True):
                    st.session_state["selected_method"] = mid
                    st.session_state["result_df"] = None
                    st.session_state["result_metadata"] = None
                    st.success(f"M{mid} secildi. 'Metod Uygulama' sekmesine geciniz.")


# --------------------------------------------------------------------------- #
# Tab 5: Export
# --------------------------------------------------------------------------- #
def render_tab_export(df: pd.DataFrame):
    st.subheader("Dışa Aktarma")

    result_df = st.session_state.get("result_df")
    metadata = st.session_state.get("result_metadata")
    result_info = st.session_state.get("result_info")

    if result_df is None:
        st.info("Dışa aktarmak için önce bir yöntem uygulayın.")
        return

    # Preview
    st.markdown("**Doldurulmuş Veri Önizleme (İlk 20 Satır)**")
    try:
        st.dataframe(result_df.head(20), use_container_width=True)
    except Exception:
        st.dataframe(result_df.head(20))

    st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        csv_bytes = get_csv_download(result_df)
        st.download_button(
            "CSV İndir",
            data=csv_bytes,
            file_name="imputed_data.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with c2:
        try:
            xlsx_bytes = get_excel_download(df, result_df)
            st.download_button(
                "Excel İndir (renk kodlu)",
                data=xlsx_bytes,
                file_name="imputed_data.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        except Exception as e:
            st.warning(f"Excel export hatası: {e}")
    with c3:
        try:
            report_bytes = get_report_download(df, result_df, result_info or {})
            st.download_button(
                "Rapor İndir (TXT)",
                data=report_bytes,
                file_name="imputation_report.txt",
                mime="text/plain",
                use_container_width=True,
            )
        except Exception as e:
            st.warning(f"Rapor export hatası: {e}")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    init_session_state()
    render_sidebar()

    st.title("Eksik Veri Analizi Dashboard")
    st.markdown("*Doktora Düzeyi • 49 İstatistiksel Yöntem*")

    df = st.session_state.get("df")
    if df is None:
        st.info("Sol panelden **Demo Verisi** yükleyin veya kendi verinizi yükleyin.")
        return

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Veri Onizleme",
        "Yontem Onerileri",
        "Metod Uygulama",
        "Sonuclar ve Karsilastirma",
        "Disa Aktarma",
    ])

    with tab1:
        render_tab_preview(df)
    with tab2:
        render_tab_recommend(df)
    with tab3:
        render_tab_method(df)
    with tab4:
        render_tab_results(df)
    with tab5:
        render_tab_export(df)


if __name__ == "__main__":
    main()
