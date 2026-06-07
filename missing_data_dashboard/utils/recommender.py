"""
Otomatik yontem oneri motoru.
Veri profilini analiz ederek hangi eksik veri yontemlerinin uygun oldugunu
puan ve gerekce ile listeler.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any


# ---------------------------------------------------------------------------
# Veri profili cikar
# ---------------------------------------------------------------------------
def profile_data(df: pd.DataFrame) -> Dict[str, Any]:
    """Veri hakkinda temel istatistikleri hesaplar."""
    n_rows, n_cols = df.shape
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

    total_cells = df.size
    total_missing = int(df.isnull().sum().sum())
    overall_missing_pct = round(100 * total_missing / total_cells, 2) if total_cells > 0 else 0.0

    per_col_missing = {
        col: round(100 * df[col].isnull().mean(), 2)
        for col in df.columns
        if df[col].isnull().any()
    }

    # Sutun bazi eksiklik oranlari
    max_col_missing = max(per_col_missing.values()) if per_col_missing else 0.0
    cols_over_30 = sum(1 for v in per_col_missing.values() if v > 30)
    cols_over_50 = sum(1 for v in per_col_missing.values() if v > 50)

    # Aykiri deger kontrolu (IQR)
    has_outliers = False
    for col in num_cols:
        s = df[col].dropna()
        if len(s) < 4:
            continue
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        if ((s < q1 - 3 * iqr) | (s > q3 + 3 * iqr)).any():
            has_outliers = True
            break

    # Zaman serisi yapisi: datetime sutun var mi veya index monoton mu?
    has_time_structure = False
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            has_time_structure = True
            break
    if not has_time_structure and n_rows > 2:
        idx = pd.to_numeric(df.index, errors="coerce")
        if not np.isnan(idx).any() and np.all(np.diff(idx) > 0):
            has_time_structure = True

    # Gizli faktor yapisi: yuksek korelasyon var mi?
    has_latent_structure = False
    if len(num_cols) >= 3:
        corr_arr = df[num_cols].corr().abs().values.copy()
        np.fill_diagonal(corr_arr, 0)
        if corr_arr.max() > 0.7:
            has_latent_structure = True

    # Cok degiskenli mi?
    is_multivariate = len(num_cols) > 1

    # Sansur belirtisi: bir sutunun min degeri diger sutunlarin %10'undan az mi?
    # (kabaca; gercek sansur siniri kullaniciya sorulmali)
    has_censoring_hint = False
    for col in num_cols:
        s = df[col].dropna()
        if len(s) > 10 and s.min() == 0 and (s == 0).mean() > 0.05:
            has_censoring_hint = True
            break

    return {
        "n_rows": n_rows,
        "n_cols": n_cols,
        "n_numeric": len(num_cols),
        "n_categorical": len(cat_cols),
        "numeric_cols": num_cols,
        "categorical_cols": cat_cols,
        "total_missing": total_missing,
        "overall_missing_pct": overall_missing_pct,
        "max_col_missing_pct": max_col_missing,
        "cols_over_30pct": cols_over_30,
        "cols_over_50pct": cols_over_50,
        "per_col_missing": per_col_missing,
        "has_outliers": has_outliers,
        "has_time_structure": has_time_structure,
        "has_latent_structure": has_latent_structure,
        "is_multivariate": is_multivariate,
        "has_censoring_hint": has_censoring_hint,
    }


# ---------------------------------------------------------------------------
# MCAR testi sonucunu al
# ---------------------------------------------------------------------------
def _run_mcar(df: pd.DataFrame) -> Dict[str, Any]:
    try:
        from utils.diagnostics import little_mcar_test
        return little_mcar_test(df)
    except Exception:
        return {"p_value": None, "chi2": None, "df": None, "interpretation": "Test calistirilamadi."}


# ---------------------------------------------------------------------------
# Oneri motoru
# ---------------------------------------------------------------------------
def recommend_methods(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Veriyi analiz ederek yontem onerilerini dondurur.

    Dondurur:
        profile   : veri profili dict
        mcar      : Little MCAR test sonucu
        mechanism : "MCAR" | "MAR/MNAR" | "Belirsiz"
        recommendations : List[dict]  — siralı oneri listesi
    """
    profile = profile_data(df)
    mcar = _run_mcar(df)

    p = mcar.get("p_value")
    if p is None:
        mechanism = "Belirsiz"
    elif p >= 0.05:
        mechanism = "MCAR"
    else:
        mechanism = "MAR / MNAR"

    m_pct = profile["overall_missing_pct"]
    is_multi = profile["is_multivariate"]
    has_cat = profile["n_categorical"] > 0
    has_out = profile["has_outliers"]
    has_time = profile["has_time_structure"]
    has_lat = profile["has_latent_structure"]
    has_cen = profile["has_censoring_hint"]
    cols_30 = profile["cols_over_30pct"]
    n_rows = profile["n_rows"]

    # Her oneri: method_id, oncelik (1=yuksek,2=orta,3=dusuk), gerekce
    recs: List[Dict] = []

    # -----------------------------------------------------------------------
    # Kural tabanlı oneri motoru
    # -----------------------------------------------------------------------

    # --- Tani yontemleri: her zaman oner ---
    recs.append({
        "id": "46", "oncelik": 1,
        "gerekce": "Little MCAR testi her analizde ilk adim olmalidir."
    })
    recs.append({
        "id": "47", "oncelik": 1,
        "gerekce": "Eksiklik gostergesi logistik regresyonu mekanizmayi aciklar."
    })

    # --- Eksiklik orani dusuk (< 5%) ---
    if m_pct < 5:
        recs.append({"id": "03", "oncelik": 1,
                     "gerekce": f"Eksiklik orani cok dusuk (%{m_pct}); ortalama atama yeterlidir."})
        recs.append({"id": "05", "oncelik": 1,
                     "gerekce": "Hot deck, dusuk eksiklikte dagilimi korur."})
        recs.append({"id": "01", "oncelik": 2,
                     "gerekce": "Tam gozlem analizi, eksiklik dusukse sapma kucuktur."})

    # --- Orta eksiklik (5-30%) + MCAR ---
    if 5 <= m_pct <= 30 and mechanism == "MCAR":
        recs.append({"id": "03", "oncelik": 1,
                     "gerekce": f"MCAR onaylanmis (%{m_pct}); ortalama atama sapmasiz."})
        if is_multi:
            recs.append({"id": "09", "oncelik": 1,
                         "gerekce": "EM algoritmasi cok degiskenli MCAR icin verimlidir."})
            recs.append({"id": "08", "oncelik": 1,
                         "gerekce": "Coklu atama (Rubin kurallari) standart tavsiyedir."})
        recs.append({"id": "06", "oncelik": 2,
                     "gerekce": "Regresyon atama, MCAR'da sapmasiz tahmin verir."})

    # --- Orta eksiklik (5-30%) + MAR/MNAR ---
    if 5 <= m_pct <= 30 and mechanism == "MAR / MNAR":
        if is_multi:
            recs.append({"id": "22", "oncelik": 1,
                         "gerekce": "MICE, MAR icin altin standart yontemdir."})
            recs.append({"id": "08", "oncelik": 1,
                         "gerekce": "Coklu atama, MAR altinda tutarli tahmin uretir."})
            recs.append({"id": "09", "oncelik": 1,
                         "gerekce": "EM algoritmasi MAR'da tutarli ve verimlidir."})
        recs.append({"id": "06", "oncelik": 2,
                     "gerekce": "Regresyon atama, MAR varsayimi altinda calisir."})
        recs.append({"id": "37", "oncelik": 2,
                     "gerekce": "Duyarlilik analizi, MAR/MNAR sinirini test eder."})

    # --- Yuksek eksiklik (> 30%) ---
    if m_pct > 30:
        recs.append({"id": "22", "oncelik": 1,
                     "gerekce": f"Yuksek eksiklik (%{m_pct}); MICE en saglam secenektir."})
        recs.append({"id": "38", "oncelik": 1,
                     "gerekce": "Bayesian MNAR, yuksek eksiklikte belirsizligi modellar."})
        recs.append({"id": "34", "oncelik": 2,
                     "gerekce": "Pattern mixture modeli MNAR olasiliginı degerlendirir."})
        recs.append({"id": "37", "oncelik": 1,
                     "gerekce": "Tipping-point analizi, hangi MNAR sapmasinin sonucu degistirdigini gosterir."})
        if cols_30 > 0:
            recs.append({"id": "48", "oncelik": 2,
                         "gerekce": f"{cols_30} sutunda eksiklik >%30; MNAR tani analizi onerilir."})

    # --- Aykiri deger ---
    if has_out:
        recs.append({"id": "29", "oncelik": 1,
                     "gerekce": "Aykiri deger tespit edildi; t-dagilimi modeli saglam atama yapar."})
        recs.append({"id": "30", "oncelik": 1,
                     "gerekce": "Huber M-tahmincisi aykiri degerlerden etkilenmez."})

    # --- Zaman serisi ---
    if has_time:
        recs.append({"id": "26", "oncelik": 1,
                     "gerekce": "Zaman serisi yapisi algilandi; interpolasyon yontemleri uygundur."})
        recs.append({"id": "25", "oncelik": 1,
                     "gerekce": "Longitudinal veri icin LOCF/mixed model atama onerilir."})
        recs.append({"id": "27", "oncelik": 2,
                     "gerekce": "Kalman smoother, durum-uzay modeli ile zaman serisini doldurur."})

    # --- Kategorik sutun ---
    if has_cat:
        recs.append({"id": "31", "oncelik": 1,
                     "gerekce": "Kategorik sutunlar mevcut; contingency table modeli uygundur."})
        recs.append({"id": "33", "oncelik": 2,
                     "gerekce": "Karma tip veri icin genel konum modeli (sayisal+kategorik) kullanilabilir."})
        if is_multi:
            recs.append({"id": "22", "oncelik": 1,
                         "gerekce": "MICE, karma tip veriyi (sayisal+kategorik) destekler."})

    # --- Gizli/latent faktor yapisi ---
    if has_lat:
        recs.append({"id": "49", "oncelik": 1,
                     "gerekce": "Yuksek korelasyon algilandi; faktor analizi gizli yapidan atama yapar."})
        recs.append({"id": "36", "oncelik": 2,
                     "gerekce": "Ortak parametre modeli gizli degiskenlere dayali atamayi destekler."})

    # --- Sansur belirtisi ---
    if has_cen:
        recs.append({"id": "45", "oncelik": 1,
                     "gerekce": "Sifir yiginmasi tespit edildi; Tobit/sansur modeli degerlendirin."})
        recs.append({"id": "44", "oncelik": 2,
                     "gerekce": "Aralikli/kaba veri modeli, sansurlu olcumler icin uygundur."})

    # --- Kucuk orneklem ---
    if n_rows < 50:
        recs.append({"id": "20", "oncelik": 2,
                     "gerekce": f"Kucuk orneklem (n={n_rows}); bootstrap SE belirsizligi dogru olcer."})
        recs.append({"id": "43", "oncelik": 3,
                     "gerekce": "Yates yontemi kucuk deneysel tasarimlar icin tarihsel referanstir."})

    # Tekrarlari kaldir, id'ye gore en yuksek onceligi tut
    seen: Dict[str, Dict] = {}
    for r in recs:
        mid = r["id"]
        if mid not in seen or r["oncelik"] < seen[mid]["oncelik"]:
            seen[mid] = r

    # Sirala: once oncelik, sonra id
    sorted_recs = sorted(seen.values(), key=lambda x: (x["oncelik"], x["id"]))

    return {
        "profile": profile,
        "mcar": mcar,
        "mechanism": mechanism,
        "recommendations": sorted_recs,
    }


# ---------------------------------------------------------------------------
# Oneri tablosu olustur (Streamlit icin DataFrame)
# ---------------------------------------------------------------------------
def build_recommendation_table(recommendations: List[Dict],
                                registry: Dict) -> pd.DataFrame:
    rows = []
    oncelik_label = {1: "Yuksek", 2: "Orta", 3: "Dusuk"}
    for rec in recommendations:
        mid = rec["id"]
        module = registry.get(mid)
        if module is None:
            continue
        info = module.METHOD_INFO
        rows.append({
            "Oncelik": oncelik_label.get(rec["oncelik"], "-"),
            "No": f"M{mid}",
            "Yontem Adi": info["name_tr"],
            "Varsayim": info["assumption"],
            "Karmasiklik": info["complexity"],
            "Neden Uygun": rec["gerekce"],
        })
    return pd.DataFrame(rows)
