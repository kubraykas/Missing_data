# EKSİK VERİ ANALİZİ DASHBOARD — SİSTEM DOKÜMANTASYONU

> Hazırlanma Tarihi: Mayıs 2026  
> Son Güncelleme: Haziran 2026  
> Versiyon: 2.1 · 49 Yöntem

---

## İÇİNDEKİLER

1. [Genel Bakış](#1-genel-bakış)
2. [Sistem Mimarisi](#2-sistem-mimarisi)
3. [Çalışma Mantığı — Uçtan Uca Veri Akışı](#3-çalışma-mantığı--uçtan-uca-veri-akışı)
4. [Session (Oturum) Yönetimi](#4-session-oturum-yönetimi)
5. [Frontend Mimarisi](#5-frontend-mimarisi)
6. [Backend API Endpointleri](#6-backend-api-endpointleri)
7. [Yöntem Mimarisi — Her Yöntem Nasıl Çalışır?](#7-yöntem-mimarisi--her-yöntem-nasıl-çalışır)
8. [Eksiklik Mekanizmaları (MCAR / MAR / MNAR)](#8-eksiklik-mekanizmaları-mcar--mar--mnar)
9. [Otomatik Yöntem Öneri Motoru — Detaylı Açıklama](#9-otomatik-yöntem-öneri-motoru--detaylı-açıklama)
   - 9.0 Motorun Çalışma Akışı
   - 9.1 Veri Profili Çıkarma (`profile_data`)
   - 9.2 MCAR Testi (`_run_mcar`)
   - 9.3 Mekanizma Kararı
   - 9.4 Kural Tabanlı Öneri Motoru (11 Kural, tam gerekçeli)
   - 9.5 Tekrar Giderme
   - 9.6 Sıralama
   - 9.7 Kural Kombinasyon Örnekleri
   - 9.8 Frontend Tablo Üretimi
   - 9.9 Öneri Çıktısı — Tam Yapı
10. [Tüm 49 Yöntem — Matematiksel Açıklama](#10-tüm-49-yöntem--matematiksel-açıklama)
11. [Görselleştirme Sistemi](#11-görselleştirme-sistemi)
12. [Ön İşleme İşlemleri](#12-ön-işleme-i̇şlemleri)
    - 12.1 Sütun İşlemleri
    - 12.2 Satır Yönetimi
    - 12.3 NLP Metin İşlemleri
    - 12.4 Otomatik Dtype Yeniden Çıkarımı
    - 12.5 İşlem Günlüğü
13. [Dışa Aktarma Sistemi](#13-dışa-aktarma-sistemi)
14. [Performans Notları](#14-performans-notları)
15. [Bilinen Sınırlamalar](#15-bilinen-sınırlamalar)
16. [Yardımcı Katman — utils/ Dosyaları](#16-yardımcı-katman--utils-dosyaları)

---

## 1. GENEL BAKIŞ

Bu uygulama, veri biliminin en yaygın sorunlarından biri olan **eksik veri** problemini çözmek için 49 farklı istatistiksel ve istatistiksel-bilgisayımlı yöntemi tek bir arayüzde sunan bir analiz platformudur.

Temel iş akışı şöyledir:

```
Veri Yükle → Ön İşle → Otomatik Öneri Al → Yöntem Seç → Uygula → İndir
```

Uygulamanın ayırt edici özellikleri:
- **Otomatik öneri motoru:** Veriyi analiz ederek hangi yöntemlerin uygun olduğunu gerekçesiyle listeler
- **49 yöntem:** Basit ortalama atamadan Bayesian MNAR'a kadar geniş yelpaze
- **Etkileşimli görselleştirme:** Eksiklik desenleri, dağılım karşılaştırmaları, korelasyon matrisleri
- **Sarı hücreli Excel çıktısı:** Algoritmanın doldurduğu hücreleri vurgular
- **Kapsamlı Ön İşleme:** Sütun ve satır yönetimi, NLP metin dönüşümü, otomatik dtype tespiti
- **İşlem Günlüğü:** Her preprocessing adımı zaman damgası ve adım numarasıyla kayıt altına alınır

---

## 2. SİSTEM MİMARİSİ

```
┌──────────────────────────────────────────────────────────────────┐
│                       KULLANICI TARAYICISI                        │
│                                                                    │
│  ┌─────────────────┐   ┌──────────────────────────────────────┐  │
│  │    SIDEBAR       │   │          6 SEKME (VIEW)              │  │
│  │                  │   │                                      │  │
│  │  • Dosya Yükleme │   │  Veri Önizleme  │  Ön İşleme       │  │
│  │  • Demo Veri     │   │  Yöntem Önerisi │  Yöntem Uygula   │  │
│  │  • 49 Yöntem     │   │  Sonuçlar       │  Dışa Aktar      │  │
│  │    Listesi       │   │                                      │  │
│  └─────────────────┘   └──────────────────────────────────────┘  │
│                                                                    │
│              React 18 + Vite + Plotly.js + KaTeX                  │
└────────────────────────┬─────────────────────────────────────────┘
                         │  fetch('/api/...')
                         │  Vite Proxy (:5173 → :8000)
                         ▼
┌──────────────────────────────────────────────────────────────────┐
│                    FastAPI BACKEND (:8000)                         │
│                                                                    │
│  ┌──────────────┐  ┌─────────────────┐  ┌────────────────────┐  │
│  │ Session Store │  │  49 Yöntem      │  │      Utils         │  │
│  │  (in-memory)  │  │  METHODS_       │  │                    │  │
│  │               │  │  REGISTRY       │  │  recommender.py    │  │
│  │  dict{sid:    │  │                 │  │  missing_viz.py    │  │
│  │    df,        │  │  m01 → m49      │  │  export.py         │  │
│  │    result_df, │  │  her biri ayrı  │  │  data_loader.py    │  │
│  │    metadata}  │  │  .py dosyası    │  │  diagnostics.py    │  │
│  └──────────────┘  └─────────────────┘  └────────────────────┘  │
│                                                                    │
│      Python · pandas · numpy · scikit-learn · scipy · plotly      │
└──────────────────────────────────────────────────────────────────┘
```

### Teknoloji Yığını

| Katman | Teknoloji | Versiyon |
|--------|-----------|---------|
| Frontend | React, Vite | 18.x, 5.x |
| Grafik | Plotly.js | 5.x |
| Matematik | KaTeX | - |
| Backend | FastAPI, Uvicorn | - |
| Veri İşleme | pandas, numpy | ≥2.0, ≥1.24 |
| İstatistik | scikit-learn, scipy, statsmodels | ≥1.3, ≥1.11, ≥0.14 |
| MICE | miceforest | ≥6.0 |
| Bayesian | PyMC | ≥5.0 |
| Excel | openpyxl | ≥3.1 |
| Görselleştirme | Plotly (Python) | ≥5.18 |

---

## 3. ÇALIŞMA MANTIĞI — UÇTAN UCA VERİ AKIŞI

```
Kullanıcı           Frontend (React)              Backend (FastAPI)
    │                       │                              │
    │── Uygulama açılır ───►│                              │
    │                       │── GET /api/methods ─────────►│ 49 yöntemi listele
    │                       │◄─ [{id,name_tr,...}×49] ─────│
    │                       │   (Sidebar'ı doldur)         │
    │                       │                              │
    │── Dosya Yükle ────────►│                              │
    │   (CSV/Excel)          │── POST /api/session ────────►│ uuid[:12] üret
    │                       │◄─ {session_id:"d85..."} ─────│
    │                       │── POST /upload ─────────────►│ pandas ile oku
    │                       │◄─ {rows,cols,missing_pct} ───│ df → session
    │                       │                              │
    │── (Ön İşleme) ────────►│                              │
    │   [opsiyonel]          │── POST /preprocess ─────────►│ drop/encode/scale
    │                       │◄─ {log, data_info} ──────────│ df güncelle
    │                       │                              │
    │── Yöntem Önerileri ───►│                              │
    │                       │── GET /profile ─────────────►│ profil_cikart()
    │                       │                              │   → little_mcar_test()
    │                       │                              │   → recommend_methods()
    │                       │◄─ {profile,mechanism,recs} ──│
    │                       │   (Öneri listesini göster)   │
    │                       │                              │
    │── Yöntem Seç ─────────►│                              │
    │   (Sidebar'dan tıkla)  │── GET /methods/{mid} ───────►│ METHOD_INFO +
    │                       │◄─ {name,params,math,...} ─────│ DEFAULT_PARAMS
    │                       │   (Parametre formu göster)   │
    │                       │                              │
    │── Yöntemi Uygula ─────►│                              │
    │   (Butona bas)         │── POST /apply/{mid} ────────►│ module.apply(df,params)
    │                       │                              │   → df_result, metadata
    │                       │◄─ {total_filled,remaining} ──│ session güncelle
    │                       │   (Sonuç kartı göster)       │
    │                       │                              │
    │── İndir ──────────────►│                              │
    │                       │── GET /export/excel ─────────►│ openpyxl ile yaz
    │                       │◄─ StreamingResponse (bytes) ──│
    │◄── dosya.xlsx ─────────│   (Blob → <a>.click())       │
```

---

## 4. SESSION (OTURUM) YÖNETİMİ

### `backend/sessions.py`

Backend tamamen **bellek tabanlı** çalışır. Veritabanı yoktur. Her session bir Python sözlüğüdür:

```python
_sessions: Dict[str, Dict] = {
    "d85ff3c9-097": {
        "df":              pd.DataFrame,   # yüklenen / ön işlenmiş veri
        "result_df":       pd.DataFrame,   # yöntem uygulandıktan sonraki veri
        "result_metadata": dict,           # yöntemin döndürdüğü istatistikler
        "result_info":     dict,           # {total_filled, remaining_missing, ...}
        "selected_method": "09",           # son seçilen yöntem kodu
    }
}
```

**Session ID üretimi:** `str(uuid.uuid4())[:12]` → örn. `"d85ff3c9-097"`

**Session canlılık kontrolü:** Frontend her büyük işlem öncesinde `GET /api/session/{sid}` ile session'ın hâlâ var olup olmadığını kontrol eder. 404 dönerse yeni session açılır. Bu davranış `context.jsx` içindeki `ensureSession()` fonksiyonunda tanımlıdır:

```javascript
const ensureSession = async () => {
    if (sessionId) {
        const alive = await api.pingSession(sessionId)
        if (alive) return sessionId
        // Eski session geçersiz, yenisini oluştur
    }
    const { session_id } = await api.createSession()
    setSessionId(session_id)
    return session_id
}
```

**Kritik kısıt:** Backend yeniden başlatıldığında `_sessions` sözlüğü sıfırlanır, tüm veriler kaybolur. Sayfa yenilenirse session ID localStorage'da saklanmadığı için yeni session açılır.

---

## 5. FRONTEND MİMARİSİ

### Global Durum — `context.jsx`

Tüm global durum React Context ile yönetilir. Tüm sekmelerin eriştiği ortak değişkenler:

| Değişken | Tipi | Açıklama |
|----------|------|----------|
| `sessionId` | string\|null | Backend session kimliği |
| `dataInfo` | object\|null | `{rows, cols, missing_count, missing_pct}` |
| `selectedMethod` | string\|null | Seçili yöntem kodu: "01"–"49" |
| `hasResult` | boolean | Yöntem uygulandı mı? |
| `resultInfo` | object\|null | `{total_filled, remaining_missing, ...}` |
| `activeView` | string | Aktif sekme: data/prep/recommend/apply/results/export |
| `error` | string\|null | Global hata mesajı |
| `loadVersion` | number | Yeni veri yüklendiğinde artan sayaç; DataView buna bağlı yenilenir |

**`loadVersion` neden var?**

Preprocessing her adımda `setDataInfo()` çağırır (satır/sütun sayısı değişir). Eğer `DataView` doğrudan `dataInfo`'ya bağlı olsaydı her preprocessing adımında Veri Önizleme yeniden yüklenirdi — bu istenmeyen bir davranıştır. `loadVersion` yalnızca **yeni bir veri yüklendiğinde** artar; bu sayede Veri Önizleme sadece yükleme anında güncellenir, preprocessing sırasında orijinal veriyi korur.

### 6 Sekme ve Görevleri

| Sekme | Dosya | İşlevi |
|-------|-------|--------|
| Veri Önizleme | `DataView.jsx` | Tablo (ilk 50 satır veya tümü), eksiklik çubuk/matris/ısı haritası grafikleri, korelasyon matrisi |
| Ön İşleme | `PrepView.jsx` | Sütun işlemleri, satır yönetimi, NLP metin dönüşümü, güncel veri önizleme, korelasyon analizi |
| Yöntem Önerileri | `RecommendView.jsx` | Otomatik profil analizi sonuçları, MCAR test sonucu, öncelikli yöntem önerileri tablosu |
| Yöntem Uygula | `ApplyView.jsx` | Seçili yöntemin açıklaması + matematiksel detay (KaTeX), parametre formu, "Yöntemi Uygula" butonu, sonuç kartı |
| Sonuçlar | `ResultsView.jsx` | Orijinal vs. sonuç karşılaştırması: tablo önizleme, dağılım grafikleri, korelasyon değişimi |
| Dışa Aktar | `ExportView.jsx` | CSV / Excel (sarı hücreli) / TXT rapor indirme |

### API İletişimi — `api.js`

Tüm HTTP istekleri `api.js` üzerinden yapılır. Temel istek fonksiyonu:

```javascript
async function req(path, opts = {}) {
    const res = await fetch('/api' + path, opts)
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }))
        throw new Error(err.detail || res.statusText)
    }
    return res
}
```

Zaman aşımı yoktur. Tüm istekler tamamlanana kadar bekler.

---

## 6. BACKEND API ENDPOINTLERİ

| Metod | Yol | İşlevi |
|-------|-----|--------|
| POST | `/api/session` | Yeni session oluştur |
| GET | `/api/session/{sid}` | Session var mı kontrol et (ping) |
| POST | `/api/session/{sid}/upload` | CSV veya Excel yükle |
| GET | `/api/session/{sid}/demo/{name}` | Demo veri yükle (iris / housing) |
| GET | `/api/session/{sid}/preview?n=50` | İlk N satırı getir |
| GET | `/api/session/{sid}/missing-stats` | Sütun bazlı eksiklik istatistikleri |
| GET | `/api/session/{sid}/column-stats` | Tip, min/max/mean, örnek değerler |
| POST | `/api/session/{sid}/preprocess` | Ön işleme adımları uygula |
| GET | `/api/session/{sid}/profile` | Veri profili + yöntem önerileri |
| GET | `/api/session/{sid}/charts/missing-bar` | Eksiklik çubuk grafik (Plotly JSON) |
| GET | `/api/session/{sid}/charts/missing-matrix` | Eksiklik desen matrisi |
| GET | `/api/session/{sid}/charts/missing-heatmap` | Eksiklik korelasyon ısı haritası |
| GET | `/api/session/{sid}/charts/data-correlation` | Veri korelasyon matrisi |
| GET | `/api/methods` | Tüm 49 yöntemin özet listesi |
| GET | `/api/methods/{mid}` | Tek yöntemin tam detayı (math_detail, param_schema, vb.) |
| **POST** | **`/api/session/{sid}/apply/{mid}`** | **Yöntemi uygula — en kritik endpoint** |
| GET | `/api/session/{sid}/result/preview` | Sonuç veri önizlemesi |
| GET | `/api/session/{sid}/result/info` | Sonuç özeti (total_filled, remaining) |
| GET | `/api/session/{sid}/result/charts/distributions` | Dağılım karşılaştırma grafikleri |
| GET | `/api/session/{sid}/result/charts/correlation` | Korelasyon değişimi grafiği |
| GET | `/api/session/{sid}/export/csv` | CSV indir |
| GET | `/api/session/{sid}/export/excel` | Sarı hücreli Excel indir |
| GET | `/api/session/{sid}/export/report` | TXT analiz raporu indir |
| GET | `/api/session/{sid}/export/prep/csv` | Preprocessing sonrası veriyi CSV indir |
| GET | `/api/session/{sid}/export/prep/excel` | Preprocessing sonrası veriyi Excel indir |

### Apply Endpoint'inin İç Çalışması

```python
@app.post("/api/session/{sid}/apply/{mid}")
def apply_method(sid: str, mid: str, body: ApplyRequest):
    sess = sessions.get(sid)                          # 1. Session bul
    module = METHODS_REGISTRY[mid]                    # 2. Yöntem modülünü al

    # 3. Parametreleri birleştir (varsayılanlar + kullanıcı girişi)
    params = dict(module.DEFAULT_PARAMS)
    for k, v in body.params.items():
        # Tip dönüşümü: string "100" → int 100
        params[k] = cast_to_original_type(params[k], v)

    # 4. Yöntemi çalıştır
    df_result, metadata = module.apply(sess["df"].copy(), params)

    # 5. Doldurulan hücre sayısını hesapla
    total_filled = sess["df"].isna().sum().sum() - df_result.isna().sum().sum()

    # 6. Session'ı güncelle
    sessions.update(sid, result_df=df_result, result_metadata=metadata, ...)

    return {"ok": True, "total_filled": total_filled, ...}
```

---

## 7. YÖNTEM MİMARİSİ — HER YÖNTEM NASIL ÇALIŞIR?

Her `methods/m??_xxx.py` dosyasının üç zorunlu bileşeni vardır:

```python
# ── 1. Meta veri ──────────────────────────────────────────────────
METHOD_INFO = {
    "id": "09",
    "name": "EM Algorithm",
    "name_tr": "EM Algoritması",
    "category": "Çoklu Atama ve EM Ailesi",
    "assumption": "MAR",        # MCAR | MAR | MNAR
    "complexity": "Yüksek",     # Düşük | Orta | Yüksek
    "mcar_ok": True,
    "mar_ok": True,
    "mnar_ok": False,
    "description": "...",
    "pros": ["..."],
    "cons": ["..."],
    "reference": "Dempster, Laird & Rubin (1977)",
}

# ── 2. Varsayılan parametreler ────────────────────────────────────
DEFAULT_PARAMS: Dict[str, Any] = {
    "max_iter": 100,    # int
    "tol": 1e-3,        # float
}

# ── 3. Uygulama fonksiyonu (asıl iş burada) ───────────────────────
def apply(df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict]:
    # ... algoritma burada çalışır ...
    return df_sonuç, metadata_sözlüğü
```

Backend, yöntemi çalıştırmak için sadece `module.apply(df, params)` çağrısını yapar. Hangi yöntem olduğunu bilmesine gerek yoktur — tüm yöntemler aynı arayüzü (interface) uygular.

**`METHODS_REGISTRY`:** `methods/__init__.py` içinde her yöntem kodu bir modüle eşlenir:

```python
METHODS_REGISTRY = {
    "01": m01_complete_case,
    "02": m02_available_case,
    ...
    "49": m49_latent_variable,
}
```

---

## 8. EKSİKLİK MEKANİZMALARI (MCAR / MAR / MNAR)

Tüm 49 yöntem bu üç mekanizmadan birine göre tasarlanmıştır. Hangi yöntemi seçeceğiniz büyük ölçüde verinizin eksiklik mekanizmasına bağlıdır:

| Mekanizma | Tam Adı | Anlamı | Test |
|-----------|---------|--------|------|
| **MCAR** | Missing Completely At Random | Eksiklik hiçbir değişkenle ilişkili değil. Örn: veri girişinde rastgele atlanan hücreler | Little testi (M46) |
| **MAR** | Missing At Random | Eksiklik gözlemlenen diğer değişkenlerle açıklanabilir. Örn: yaşlı kişilerin gelir sütununu doldurmama eğilimi (yaş gözlemlenmiş) | Lojistik regresyon (M47) |
| **MNAR** | Missing Not At Random | Eksiklik bizzat o değerin kendisiyle ilişkili. Örn: geliri düşük olanların gelir sütununu boş bırakması | Duyarlılık analizi (M37) |

### Mekanizma Belirleme Akışı

```
Veri yüklendi
      │
      ▼
Little MCAR Testi (M46)
      │
      ├── p ≥ 0.05 → MCAR muhtemel → M03, M09, M08 öner
      │
      ├── p < 0.05 → MAR veya MNAR
      │         │
      │         ├── Lojistik Regresyon (M47): eksiklik göstergesi
      │         │   diğer değişkenlerle açıklanıyor mu?
      │         │   ├── Evet → MAR muhtemel → M22, M08, M09 öner
      │         │   └── Hayır → MNAR şüphesi → M34, M37, M38 öner
      │
      └── p = None (test çalışmadı) → "Belirsiz" → tüm uygun önerileri sun
```

---

## 9. OTOMATİK YÖNTEM ÖNERİ MOTORU — DETAYLI AÇIKLAMA

Bu bölüm uygulamanın en özgün parçasıdır. `utils/recommender.py` dosyasındaki motor, veriyi otomatik analiz ederek hangi yöntemlerin uygun olduğunu gerekçesiyle listeler. Motor **hiç parametre gerektirmez** — yüklenen veriyi okur ve tamamen otomatik karar üretir.

---

### 9.0 Motorun Çalışma Akışı

```
Veri Yüklendi
      │
      ▼
┌─────────────────────────────────┐
│  Adım 1: profile_data(df)       │  ← 11 özellik hesapla
│  - eksiklik oranları            │
│  - sütun tipleri                │
│  - aykırı değer                 │
│  - zaman serisi                 │
│  - gizli faktör                 │
│  - sansürleme                   │
│  - örneklem büyüklüğü           │
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────┐
│  Adım 2: _run_mcar(df)          │  ← Little (1988) χ² testi
│  → p_value (veya None)          │
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────┐
│  Adım 3: Mekanizma kararı       │
│  p ≥ 0.05  → MCAR              │
│  p < 0.05  → MAR / MNAR        │
│  p = None  → Belirsiz           │
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────┐
│  Adım 4: 11 Kural motoru        │  ← Koşullar paralel değerlendirilir
│  Her kural → öneri listesi      │  ← Aynı anda birden fazla kural ateşlenebilir
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────┐
│  Adım 5: Tekrar giderme         │  ← Aynı yöntem birden önerilmişse
│  Öncelik: min(oncelik) alınır   │     en yüksek öncelik kazanır
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────┐
│  Adım 6: Sıralama               │  ← (öncelik, id) anahtarıyla ASC sırala
│  → sorted_recs listesi          │
└─────────────────────────────────┘
```

---

### 9.1 Adım 1 — Veri Profili Çıkarma: `profile_data(df)`

Motor önce `profile_data()` fonksiyonunu çağırır. Bu fonksiyon veri hakkında **11 bağımsız özellik** hesaplar; her özellik sonraki kural motorunun bir girdisidir.

#### 9.1.1 Eksiklik Oranı Hesaplama

```python
total_cells    = df.size                              # n_rows × n_cols
total_missing  = df.isnull().sum().sum()
overall_pct    = 100 * total_missing / total_cells    # Genel oran
per_col_missing = {col: 100 * df[col].isnull().mean() for col in df.columns}
max_col_missing = max(per_col_missing.values())       # En yüksek sütun oranı
cols_over_30    = Σ 1[per_col_pct > 30]
cols_over_50    = Σ 1[per_col_pct > 50]
```

Genel eksiklik oranı (`overall_pct`) **eksiklik bandı kurallarını** belirler (< %5 / %5–30 / > %30). Sütun bazlı oranlar ise yüksek eksiklikli sütun sayısını ölçer.

#### 9.1.2 Sütun Tipi Sayımı

```python
num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
n_numeric     = len(num_cols)   # sayısal sütun sayısı
n_categorical = len(cat_cols)   # kategorik sütun sayısı
is_multivariate = n_numeric > 1 # çok değişkenli mi?
```

`is_multivariate = True` olmadan M08, M09, M22 gibi çok değişkenli yöntemler önerilemez — bu değişken bazı kuralların **etkinleşme koşulunun** parçasıdır.

#### 9.1.3 Aykırı Değer Tespiti (IQR × 3 Kuralı)

```python
for col in num_cols:
    s = df[col].dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    if ((s < q1 - 3*iqr) | (s > q3 + 3*iqr)).any():
        has_outliers = True
        break   # İlk tespit yeterli
```

**Neden IQR × 3?** Standart IQR × 1.5 normal dağılımda %0.7'lik kuyruğu yakalar. IQR × 3 ise yalnızca %0.01'lik aşırı uçları — sadece gerçek ekstrem değerlerde `has_outliers = True` döner, sıradan geniş dağılımlarda yanlış alarm vermez.

`has_outliers = True` → Kural 6 tetiklenir → M29 (Robust-t) ve M30 (Huber) önerilir.

#### 9.1.4 Zaman Serisi Yapısı Tespiti

İki bağımsız yol birleştirilir:

```python
# YOL 1: datetime türünde sütun var mı?
for col in df.columns:
    if pd.api.types.is_datetime64_any_dtype(df[col]):
        has_time_structure = True; break

# YOL 2: DataFrame indeksi monoton artan tam sayı mı?
if not has_time_structure and n_rows > 2:
    idx = pd.to_numeric(df.index, errors="coerce")
    if not np.isnan(idx).any() and np.all(np.diff(idx) > 0):
        has_time_structure = True
```

**Neden iki yol?** Kullanıcı zaman sütununu datetime'a çevirmemiş olabilir; ya da zaman serisi verisi satır sırası (0, 1, 2…) ile temsil ediliyor olabilir. Her iki durum da yakalanır.

`has_time_structure = True` → Kural 7 tetiklenir → M25, M26, M27 önerilir.

#### 9.1.5 Gizli Faktör Yapısı Tespiti

```python
if len(num_cols) >= 3:
    corr_arr = df[num_cols].corr().abs().values.copy()
    np.fill_diagonal(corr_arr, 0)           # Köşegen sıfırlanır (kendisiyle korelasyon)
    has_latent_structure = corr_arr.max() > 0.7
```

**Neden |r| > 0.7 eşiği?** Cohen (1988) kılavuzuna göre |r| > 0.5 güçlü, |r| > 0.7 çok güçlü korelasyon. Bu seviye, iki değişkenin ortak bir gizli faktör paylaştığına dair güçlü sinyal verir. 3 sütun minimum şartı, kovaryans matrisinin anlamlı olması için gereklidir.

`has_latent_structure = True` → Kural 9 tetiklenir → M49 (Faktör Analizi) ve M36 (Ortak Parametre) önerilir.

#### 9.1.6 Sansürleme Sinyali Tespiti

```python
for col in num_cols:
    s = df[col].dropna()
    if len(s) > 10 and s.min() == 0 and (s == 0).mean() > 0.05:
        has_censoring_hint = True; break
```

**Mantığı:** Sansürlü verinin tipik belirtisi sıfırda yığılmadır (örn. "ölçüm cihazının ölçeği aşan değerler 0 olarak kaydedildi"). `min == 0` ve `%5'ten fazla sıfır` bu örüntüyü yakalar.

`has_censoring_hint = True` → Kural 10 tetiklenir → M45 (Tobit/Sansür) ve M44 (Kaba Veri) önerilir.

#### 9.1.7 Profil Çıktısı — Tam Sözlük

`profile_data()` şu anahtarları içeren bir sözlük döndürür:

| Anahtar | Tip | Açıklama |
|---|---|---|
| `n_rows` | int | Satır sayısı |
| `n_cols` | int | Sütun sayısı |
| `n_numeric` | int | Sayısal sütun sayısı |
| `n_categorical` | int | Kategorik sütun sayısı |
| `numeric_cols` | list | Sayısal sütun adları |
| `categorical_cols` | list | Kategorik sütun adları |
| `total_missing` | int | Toplam eksik hücre sayısı |
| `overall_missing_pct` | float | Genel eksiklik yüzdesi |
| `max_col_missing_pct` | float | En yüksek sütun eksiklik oranı |
| `cols_over_30pct` | int | >%30 eksiklikli sütun sayısı |
| `cols_over_50pct` | int | >%50 eksiklikli sütun sayısı |
| `per_col_missing` | dict | `{sütun: %}` sözlüğü |
| `has_outliers` | bool | Aykırı değer var mı (IQR×3) |
| `has_time_structure` | bool | Zaman serisi yapısı var mı |
| `has_latent_structure` | bool | Gizli faktör yapısı var mı (r>0.7) |
| `is_multivariate` | bool | Sayısal sütun > 1 mi |
| `has_censoring_hint` | bool | Sansürleme sinyali var mı |

---

### 9.2 Adım 2 — MCAR Testi: `_run_mcar(df)`

```python
def _run_mcar(df):
    try:
        from utils.diagnostics import little_mcar_test
        return little_mcar_test(df)
    except Exception:
        return {"p_value": None, ...}  # Hata: test çalışmadı
```

`diagnostics.little_mcar_test(df)` çağrılır. Hata olursa (sayısal sütun yoksa, matris tekil ise vb.) `p_value = None` döner ve mekanizma "Belirsiz" olarak atanır.

**Little (1988) test istatistiği:**

$J$ farklı eksiklik deseni üzerinde:

$$d^2 = \sum_{j=1}^{J} n_j\, (\bar{y}_j - \hat{\mu}_{o_j})^T\, \hat{\Sigma}_{o_j o_j}^{-1}\, (\bar{y}_j - \hat{\mu}_{o_j})$$

- $n_j$: desen $j$'deki satır sayısı
- $\bar{y}_j$: desen $j$'de gözlemlenen değişkenlerin grup ortalaması
- $\hat{\mu}_{o_j}$: tüm veri üzerinden mevcut-vaka ortalamaları (aynı değişkenler için)
- $\hat{\Sigma}_{o_j o_j}$: gözlemlenen değişkenlerin kovaryans alt matrisi

H₀ altında:

$$d^2 \sim \chi^2\!\left(\sum_j (k_j - 1)\right), \quad k_j = |\mathcal{O}_j|$$

| p-değeri | Karar | Mekanizma |
|---|---|---|
| $p \geq 0.05$ | H₀ reddedilemez | **MCAR** |
| $p < 0.05$ | H₀ reddedildi | **MAR / MNAR** |
| `None` | Test çalışmadı | **Belirsiz** |

---

### 9.3 Adım 3 — Mekanizma Kararı

```python
p = mcar.get("p_value")
if   p is None  : mechanism = "Belirsiz"
elif p >= 0.05  : mechanism = "MCAR"
else            : mechanism = "MAR / MNAR"
```

Bu üç değer, aşağıdaki kural motorunda eksiklik bandı kurallarının (Kural 3 ve 4) hangi kolunu aktive edeceğini belirler.

**Önemli Not:** Motor MAR ile MNAR'ı bu aşamada birbirinden ayıramaz. MAR ile MNAR ayrımı tanımsal olarak veriden yapılamaz (Molenberghs 2008). Bu nedenle her iki durum aynı etiketi paylaşır ve yüksek eksiklik durumunda MNAR duyarlılık yöntemleri de ek olarak önerilir.

---

### 9.4 Adım 4 — Kural Tabanlı Öneri Motoru

11 kural **paralel** değerlendirilir — birbirini dışlamaz. Birden fazla kural aynı anda ateşlenebilir. Her kural bağımsız öneri üretir; sonraki adımda tekrarlar giderilir.

Her öneri nesnesi şu yapıya sahiptir:
```python
{"id": "22", "oncelik": 1, "gerekce": "MICE, MAR için altın standarttır."}
```
`oncelik`: `1` = Yüksek, `2` = Orta, `3` = Düşük.

---

#### KURAL 1 — Her Zaman: Tanısal Yöntemler

**Tetiklenme koşulu:** Koşulsuz — her veri setinde çalışır.

```python
recs.append({"id": "46", "oncelik": 1, "gerekce": "Little MCAR testi her analizde ilk adım olmalıdır."})
recs.append({"id": "47", "oncelik": 1, "gerekce": "Eksiklik göstergesi lojistik regresyonu mekanizmayı açıklar."})
```

**Neden bu iki yöntem her zaman önerilir?**

- **M46 (Little MCAR Testi):** Eksiklik mekanizması bilinmeden herhangi bir atama yöntemi seçmek kör bir deneme olur. M46 bu mekanizmayı istatistiksel olarak test eder. Tüm sonraki kararların zeminini oluşturur.
- **M47 (MAR Analizi):** Little testi MCAR/MAR ayrımını yapar; ancak hangi değişkenin eksikliği hangi değişkenle ilişkili olduğunu söylemez. M47 lojistik regresyon katsayılarıyla bu soruyu yanıtlar. Anlamlı $\hat{\beta}_{jk}$ → $k$ değişkeni $j$ sütununun eksikliğini açıklıyor → MAR kanıtı.

**Öncelik neden 1?** Strateji seçimini doğrudan belirleyen tanısal adımlar olduğu için en yüksek öncelik atanır.

---

#### KURAL 2 — Eksiklik Oranı < %5: Basit Yöntemler Yeterli

**Tetiklenme koşulu:** `overall_missing_pct < 5`

```python
if m_pct < 5:
    M03  → Öncelik 1   "Oran çok düşük; ortalama atama yeterlidir."
    M05  → Öncelik 1   "Hot deck, düşük eksiklikte dağılımı korur."
    M01  → Öncelik 2   "Tam gözlem analizi, eksiklik düşükse sapma küçüktür."
```

**Teorik dayanak:**

Eksiklik oranı düşük olduğunda ($< \%5$) karmaşık yöntemlerin getireceği istatistiksel kazanç sınırlıdır; ancak hesaplama maliyetleri orantısız büyür.

- **M03 önerisi gerekçesi:** Van Buuren (2018)'in kılavuzuna göre %5'in altında ortalama atama ile çoklu atama arasındaki fark ihmal edilebilir. Varyans küçülmesi sorunlu olmakla birlikte, bu kadar az hücre analitik sonuçları anlamlı ölçüde etkilemez.
- **M05 önerisi gerekçesi:** Gerçek gözlemlenen değerlerden örnekleme yapan hot deck, dağılım şeklini korur ve eksiliklerin modeldeki yükünü M03'ten daha az bırakır.
- **M01 önerisi gerekçesi (Öncelik 2):** Yalnızca %5 satır silinir; bu durumda örneklem kaybı küçüktür ve MCAR altında sapma ihmal edilebilir. Ancak M03/M05 veriyi siler yerine doldurduğundan tercih sırasında ikinci plana çekilir.

---

#### KURAL 3 — Orta Eksiklik (%5–30) + MCAR: Verimli Parametrik Yöntemler

**Tetiklenme koşulu:** `5 ≤ m_pct ≤ 30 AND mechanism == "MCAR"`

```python
if 5 <= m_pct <= 30 and mechanism == "MCAR":
    M03              → Öncelik 1   "MCAR onaylanmış; ortalama atama sapmasız."
    M09 [is_multi]   → Öncelik 1   "EM, çok değişkenli MCAR için verimlidir."
    M08 [is_multi]   → Öncelik 1   "Çoklu atama, Rubin kuralları standart tavsiye."
    M06              → Öncelik 2   "Regresyon atama, MCAR'da sapmasız tahmin."
```

**Teorik dayanak:**

MCAR mekanizması altında eksiklik herhangi bir değişkenle ilişkili değildir. Bu durumda:

- **M03 uygunluğu:** $E[\hat{\mu}_{CC}] = \mu$ — ortalama atama MCAR'da yansızsızdır. Yalnızca varyansı küçültür, bu %5–30 aralığında kabul edilebilir.
- **M09 uygunluğu:** EM algoritması $\ell(\mu, \Sigma | X_{obs})$ maksimize eder. MCAR'da bu olabilirlik FIML eşdeğeridir; tüm mevcut veriyi kullanır. `is_multivariate` zorunlu çünkü EM kovaryans yapısını modeller — tek değişkende anlamsız.
- **M08 uygunluğu:** Rubin (1987) çoklu atamasının geçerlilik koşulları MCAR altında daha güçlü sağlanır. Belirsizliği doğru aktaran altın standarttır.
- **M06 Öncelik 2:** OLS MCAR'da sapmasız ancak belirsizliği aktarmaz (tek atama yapılır). M08/M09'dan daha az güvenilir olduğu için orta öncelik.

---

#### KURAL 4 — Orta Eksiklik (%5–30) + MAR/MNAR: Kovaryat Kullanan Yöntemler

**Tetiklenme koşulu:** `5 ≤ m_pct ≤ 30 AND mechanism == "MAR / MNAR"`

```python
if 5 <= m_pct <= 30 and mechanism == "MAR / MNAR":
    M22 [is_multi]   → Öncelik 1   "MICE, MAR için altın standarttır."
    M08 [is_multi]   → Öncelik 1   "Çoklu atama, MAR altında tutarlı."
    M09 [is_multi]   → Öncelik 1   "EM, MAR'da tutarlı ve verimli."
    M06              → Öncelik 2   "Regresyon atama, MAR varsayımı altında çalışır."
    M37              → Öncelik 2   "Duyarlılık analizi, MAR/MNAR sınırını test eder."
```

**Teorik dayanak:**

MAR mekanizması altında eksiklik gözlemlenen diğer değişkenlerle açıklanabilir. Bu yüzden **kovaryat bilgisini kullanan** yöntemler gereklidir — basit ortalama atama artık yansızsız değildir.

- **M22 (MICE) birinci öncelik:** Van Buuren & Groothuis-Oudshoorn (2011) — her değişken için ayrı koşullu model kurulur. Farklı değişken tiplerini (sayısal, kategorik) destekler. MAR altında uygulamada altın standarttır. `is_multivariate` zorunlu çünkü zincirlenmiş denklemler birden fazla değişken gerektirir.
- **M08 ve M09 birinci öncelik:** MAR geçerlilik koşullarını sağlar; her ikisi de $E[\hat{Q}] = Q$ (yansızlık) garanti eder.
- **M06 ikinci öncelik:** Tek atama yapar, belirsizlik aktarılmaz. Hızlı bir ön analiz için kullanılabilir.
- **M37 ikinci öncelik:** MNAR olasılığını tamamen göz ardı etmek risklidir. Duyarlılık analizi "sonuçlarım MNAR varsayımına ne kadar duyarlı?" sorusunu yanıtlar.

---

#### KURAL 5 — Yüksek Eksiklik (> %30): MNAR Şüphesi Yüksek

**Tetiklenme koşulu:** `m_pct > 30`

```python
if m_pct > 30:
    M22              → Öncelik 1   "Yüksek eksiklik; MICE en sağlam seçenek."
    M38              → Öncelik 1   "Bayesian MNAR, belirsizliği modellar."
    M37              → Öncelik 1   "Tipping-point: hangi kayma sonucu değiştirir?"
    M34              → Öncelik 2   "Pattern mixture MNAR olasılığını değerlendirir."
    M48 [cols_30>0]  → Öncelik 2   "MNAR tanı: yüksek eksiklikli sütunlar analiz edilir."
```

**Teorik dayanak:**

Yüksek eksiklik oranında ($> \%30$) iki istatistiksel gerçek devreye girer:

1. **MNAR olasılığı artar:** Değeri olmayan gözlemlerin değerle ilişkili olma ihtimali yüksek eksiklikte göz ardı edilemez (Scharfstein et al. 1999).
2. **MAR varsayımı altında bile yöntemler zayıflar:** Çok az gözlemlenen veri, parametrelerin güvenilir tahmin edilmesini zorlaştırır.

- **M22 birinci öncelik:** Veri tipi çeşitliliğini ve yüksek eksikliği en iyi kaldıran yöntem; miceforest Random Forest modeli sayesinde doğrusal olmayan ilişkileri de yakalar.
- **M38 (Bayesian MNAR) birinci öncelik:** MNAR mekanizmasını açıkça modelleyen ve posterior belirsizliği ölçen yöntemdir.
- **M37 (Tipping Point) birinci öncelik:** Tipping-point analizi "hangi MNAR kaymasında sonuç anlamlı değişir?" sorusunu yanıtlar. Yüksek eksiklikte yayın/karar için zorunlu duyarlılık kontrolüdür.
- **M34 ikinci öncelik:** Pattern mixture $\delta$-parametresi ile MAR → MNAR geçişini modelleyen teorik çerçeve sunar.
- **M48 ikinci öncelik:** `cols_over_30pct > 0` koşuluyla yalnızca gerçekten yüksek eksiklikli sütunlar varsa eklenir — gereksiz tanı önlenir.

---

#### KURAL 6 — Aykırı Değer Var: Sağlam Tahminleyiciler

**Tetiklenme koşulu:** `has_outliers == True`

```python
if has_out:
    M29  → Öncelik 1   "Aykırı değer tespit edildi; t-dağılımı modeli sağlam atama yapar."
    M30  → Öncelik 1   "Huber M-tahmincisi aykırı değerlerden etkilenmez."
```

**Teorik dayanak:**

Standart EM ve MI yöntemleri $\mathcal{N}(\mu, \Sigma)$ varsayar. Aykırı değer varken:

$$\hat{\mu}_{OLS} = \bar{X} \quad \text{(yüksek sapma)}$$

- **M29 (Robust-t) gerekçesi:** $t_\nu(\mu,\Sigma)$ dağılımı ağır kuyruklu. $u_i = (\nu+p)/(\nu+d_i^2)$ ağırlığı aykırı değerleri otomatik küçültür. $\nu=4$ için normal dağılımdan ~3 kat daha uzak gözlemler neredeyse yok sayılır.
- **M30 (Huber) gerekçesi:** $\psi_k$ etki fonksiyonu $|r| \leq k$ içinde doğrusal, dışında sabit — aykırı değerin ortalamayı çekme gücünü kırar.

Bu kural, eksiklik mekanizması veya eksiklik oranı ne olursa olsun tetiklenir. Dolayısıyla başka kurallarla birleşebilir.

---

#### KURAL 7 — Zaman Serisi Yapısı Var: Zamansal Tutarlılık Korunmalı

**Tetiklenme koşulu:** `has_time_structure == True`

```python
if has_time:
    M26  → Öncelik 1   "Zaman serisi yapısı; interpolasyon yöntemleri uygundur."
    M25  → Öncelik 1   "Longitudinal veri; LOCF/mixed model atama önerilir."
    M27  → Öncelik 2   "Kalman smoother, durum-uzay modeli ile zaman serisini doldurur."
```

**Teorik dayanak:**

Zaman serisi verisinde gözlemler bağımsız değildir: $\text{Cov}(X_t, X_{t+k}) = f(k)$ (otokovaryans). Bu bağımlılığı görmezden gelen yöntemler (M03, M06 gibi) zamansal tutarlılığı bozar.

- **M26 (Interpolasyon) gerekçesi:** Ardışık gözlemler arasında enterpolasyon, serinin süreklilik özelliğini korur. Linear/spline interpolasyon $E[X_t | X_{t-h}, X_{t+h}]$ koşullu beklentisine yaklaşır.
- **M25 (Boylamsal/LOCF) gerekçesi:** Klinik araştırmalarda LOCF standart yöntemdir (ICH E9 kılavuzu). Son gözlemin taşınması, stabil süreçlerde zaman otokorelasyonunu korur.
- **M27 (Kalman) Öncelik 2 gerekçesi:** Optimal doğrusal tahmin sağlar, ancak Q/R parametrelerini gerektirir. Kullanıcı bu parametreleri bilmiyorsa varsayılan 1.0 değerleri uygun olmayabilir.

---

#### KURAL 8 — Kategorik Sütun Var: Frekans Tabanlı Modeller

**Tetiklenme koşulu:** `n_categorical > 0`

```python
if has_cat:
    M31              → Öncelik 1   "Kategorik sütunlar mevcut; contingency table uygundur."
    M33              → Öncelik 2   "Karma tip için genel konum modeli."
    M22 [is_multi]   → Öncelik 1   "MICE, karma tip veriyi (sayısal+kategorik) destekler."
```

**Teorik dayanak:**

Normal dağılıma dayalı yöntemler (M09, M08, M15) kategorik değerlere uygulanamaz. Kategorik veri için olasılık dağılımı Multinomial veya Categorical olmalıdır.

- **M31 (Contingency) gerekçesi:** Gözlemlenen frekans dağılımından $\hat{p}_{jk}$ tahmin edilir; eksikler bu dağılımdan çekilir. Parametrik varsayım yoktur.
- **M33 (Genel Konum) gerekçesi:** Little & Schluchter (1985) — kategorik kombinasyonlara göre gruplanmış MVN; karma tipin en teorik doğru modeli.
- **M22 (MICE) Öncelik 1 gerekçesi:** MICE, her değişkene uygun model atar (sayısal → regresyon, kategorik → lojistik). `is_multivariate` şartı: zincirlenmiş denklemler tek değişkende anlamsız.

---

#### KURAL 9 — Gizli Faktör Yapısı Var (|r| > 0.7): Boyut İndirgeme Tabanlı

**Tetiklenme koşulu:** `has_latent_structure == True`

```python
if has_lat:
    M49  → Öncelik 1   "Yüksek korelasyon; faktör analizi gizli yapıdan atama yapar."
    M36  → Öncelik 2   "Ortak parametre modeli gizli değişkene dayalı atamayı destekler."
```

**Teorik dayanak:**

$|r_{jk}| > 0.7$ iki değişken arasında ortak bir gizli faktörün varlığına işaret eder. Bu faktörü açıkça modele dahil etmek:

- Daha az serbestlik derecesi kullanır
- Eksik değerlerin tek bir ortak kaynaktan türetilmesini sağlar

- **M49 (Faktör Analizi) gerekçesi:** $X_i = \mu + \Lambda F_i + \varepsilon_i$ modelinde $F_i$ gizli faktör. Eksik $X_{ij}$, tahmin edilen $F_i$'den yeniden üretilir. Rubin & Thayer (1982) EM-FA atamasının MAR altında tutarlı olduğunu kanıtladı.
- **M36 (Ortak Parametre) Öncelik 2:** PCA ile pratik yaklaşım; teorik olarak M49'dan daha zayıf ancak daha hızlı.

---

#### KURAL 10 — Sansürleme Sinyali Var: Tobit Modeli

**Tetiklenme koşulu:** `has_censoring_hint == True`

```python
if has_cen:
    M45  → Öncelik 1   "Sıfır yığılması; Tobit/sansür modeli değerlendirin."
    M44  → Öncelik 2   "Aralıklı/kaba veri modeli, sansürlü ölçümler için uygun."
```

**Teorik dayanak:**

Sansürlü veriye (örn. $X_{ij} > L$ yalnızca gözlemlenebilir) standart ortalama atama uygulandığında `E[X_{ij}] > E[X_{ij} | X_{ij} > L]` — sistematik düşük tahmin oluşur.

- **M45 (Tobit) gerekçesi:** Tobin (1958) kesilmiş normal beklentisi $E[X|X>L] = \mu + \sigma \cdot \lambda(\alpha)$ doğru atama değerini verir.
- **M44 (Kaba Veri) Öncelik 2:** Değer tam bilinmiyor ama aralık biliniyor — truncated normal örneklemesi daha gerçekçi.

---

#### KURAL 11 — Küçük Örneklem (n < 50): Belirsizlik Ölçümü Kritik

**Tetiklenme koşulu:** `n_rows < 50`

```python
if n_rows < 50:
    M20  → Öncelik 2   "Küçük örneklem; bootstrap SE belirsizliği doğru ölçer."
    M43  → Öncelik 3   "Yates yöntemi küçük deneysel tasarımlar için referans."
```

**Teorik dayanak:**

Küçük örneklemde ($n < 50$) asimptotik teoriye dayalı standart hatalar güvenilir değildir. Özellikle:

$$\widehat{SE}_{asymp} = \sqrt{\hat{\Sigma}/n} \quad \text{(geçersiz küçük n'de)}$$

- **M20 (Bootstrap) gerekçesi:** Efron (1994) — yeniden örnekleme ile dağılım empirik olarak tahmin edilir. $n < 50$'de asimptotik yaklaşımdan üstündür.
- **M43 (Yates) Öncelik 3:** Deneysel tasarım verilerinde tek eksik hücre için analitik formül — çok spesifik bir durum, bu yüzden en düşük öncelik.

---

### 9.5 Adım 5 — Tekrar Giderme

Birden fazla kural aynı yöntemi önerebilir (örn. M22 hem Kural 4'te hem Kural 8'de çıkabilir). Motor **her yöntem için yalnızca en yüksek önceliği tutar**:

```python
seen: Dict[str, Dict] = {}
for r in recs:
    mid = r["id"]
    if mid not in seen or r["oncelik"] < seen[mid]["oncelik"]:
        seen[mid] = r   # Daha yüksek öncelikli (daha küçük sayı) kazanır
```

**Örnek:** M22 Kural 4'te öncelik 1, Kural 8'de öncelik 1 ile geliyor → her ikisi de 1, ilk gelen tutulur. Ama M06 Kural 3'te öncelik 2, Kural 4'te öncelik 2 → yine öncelik 2 tutulur.

---

### 9.6 Adım 6 — Sıralama

```python
sorted_recs = sorted(seen.values(), key=lambda x: (x["oncelik"], x["id"]))
```

Önce öncelik düzeyi (1 → 2 → 3), sonra yöntem kimliği sayısal sırayla. Bu deterministik sıralama her çalıştırmada tutarlı çıktı üretir.

---

### 9.7 Kural Kombinasyon Örnekleri

#### Örnek A: Düşük eksiklik, MCAR, sayısal veri, aykırı değer yok

| Özellik | Değer |
|---|---|
| `overall_pct` | 3.2 |
| `mechanism` | MCAR |
| `is_multivariate` | True |
| `has_outliers` | False |
| `has_time_structure` | False |
| `n_categorical` | 0 |

Tetiklenen kurallar: **1, 2**

| Öncelik | Yöntem | Kural |
|---|---|---|
| 1 | M46, M47 | Kural 1 |
| 1 | M03, M05 | Kural 2 |
| 2 | M01 | Kural 2 |

#### Örnek B: Yüksek eksiklik, MAR/MNAR, karma veri, aykırı değer var

| Özellik | Değer |
|---|---|
| `overall_pct` | 42.0 |
| `mechanism` | MAR / MNAR |
| `is_multivariate` | True |
| `has_outliers` | True |
| `n_categorical` | 3 |
| `has_latent_structure` | True |

Tetiklenen kurallar: **1, 5, 6, 8, 9**

| Öncelik | Yöntem | Açıklama |
|---|---|---|
| 1 | M22 | Kural 5 (yüksek eksiklik) + Kural 8 (kategorik) → öncelik 1 tutuldu |
| 1 | M29, M30 | Kural 6 (aykırı değer) |
| 1 | M37, M38 | Kural 5 (yüksek eksiklik) |
| 1 | M31 | Kural 8 (kategorik) |
| 1 | M46, M47 | Kural 1 |
| 1 | M49 | Kural 9 (gizli faktör) |
| 2 | M34, M48 | Kural 5 |
| 2 | M33 | Kural 8 |
| 2 | M36 | Kural 9 |

---

### 9.8 `build_recommendation_table()` — Frontend Tablosu

```python
def build_recommendation_table(recommendations, registry):
    oncelik_label = {1: "Yüksek", 2: "Orta", 3: "Düşük"}
    rows = []
    for rec in recommendations:
        info = registry[rec["id"]].METHOD_INFO
        rows.append({
            "Öncelik"    : oncelik_label[rec["oncelik"]],
            "No"         : f"M{rec['id']}",
            "Yöntem Adı" : info["name_tr"],
            "Varsayım"   : info["assumption"],
            "Karmaşıklık": info["complexity"],
            "Neden Uygun": rec["gerekce"],
        })
    return pd.DataFrame(rows)
```

`METHODS_REGISTRY`'den (`methods/__init__.py`) her yöntemin `METHOD_INFO` alanı çekilir ve gerekçeyle birleştirilerek DataFrame döndürülür. Frontend bu DataFrame'i `RecommendView.jsx`'te tablo olarak gösterir.

---

### 9.9 Öneri Çıktısı — Tam Yapı

`recommend_methods(df)` şu sözlüğü döndürür:

```json
{
  "profile": {
    "n_rows": 500,
    "n_cols": 8,
    "n_numeric": 6,
    "n_categorical": 2,
    "overall_missing_pct": 18.4,
    "max_col_missing_pct": 31.2,
    "cols_over_30pct": 1,
    "cols_over_50pct": 0,
    "has_outliers": true,
    "has_time_structure": false,
    "has_latent_structure": true,
    "is_multivariate": true,
    "has_censoring_hint": false
  },
  "mechanism": "MAR / MNAR",
  "mcar": {
    "chi2": 214.7,
    "df": 28,
    "p_value": 0.000003,
    "interpretation": "MCAR reddedildi (p < 0.05)"
  },
  "recommendations": [
    {"id": "22", "oncelik": 1, "gerekce": "MICE, MAR için altın standarttır."},
    {"id": "29", "oncelik": 1, "gerekce": "Aykırı değer tespit edildi; t-dağılımı modeli sağlam atama yapar."},
    {"id": "30", "oncelik": 1, "gerekce": "Huber M-tahmincisi aykırı değerlerden etkilenmez."},
    {"id": "37", "oncelik": 2, "gerekce": "Duyarlılık analizi, MAR/MNAR sınırını test eder."},
    {"id": "46", "oncelik": 1, "gerekce": "Little MCAR testi her analizde ilk adım olmalıdır."},
    {"id": "47", "oncelik": 1, "gerekce": "Eksiklik göstergesi lojistik regresyonu mekanizmayı açıklar."},
    {"id": "49", "oncelik": 1, "gerekce": "Yüksek korelasyon alındı; faktör analizi gizli yapıdan atama yapar."},
    ...
  ]
}
```

---

## 10. TÜM 49 YÖNTEM — MATEMATİKSEL AÇIKLAMA

Her yöntem `methods/m??_xxx.py` dosyasında tanımlıdır. Aşağıdaki açıklamalar gerçek kod implementasyonunu **ve** matematiksel temeli esas alır.

**Notasyon Sözlüğü (tüm bölüm boyunca geçerli):**

| Sembol | Anlamı |
|---|---|
| $n$ | Gözlem (satır) sayısı |
| $p$ | Değişken (sütun) sayısı |
| $X$ | $n \times p$ veri matrisi |
| $X_{obs}$ | Gözlemlenen değerler alt matrisi |
| $X_{mis}$ | Eksik değerler alt matrisi |
| $R$ | $n \times p$ eksiklik göstergesi matrisi ($R_{ij}=1$ gözlenmiş, $0$ eksik) |
| $\mu$ | $p$-boyutlu ortalama vektörü |
| $\Sigma$ | $p \times p$ kovaryans matrisi |
| $\hat{\cdot}$ | Tahmin edilen parametre |

---

### KATEGORİ 1: TEMEL YAKLAŞIMLAR (M01–M07)

---

**M01 — Tam Vaka Analizi** (`m01_complete_case.py`)  
Varsayım: MCAR | Karmaşıklık: Düşük | Referans: Little & Rubin (2020)

**Matematiksel temel:**

Herhangi bir $j$ için $R_{ij}=0$ olan tüm satırlar $i$ silinir. Analiz yalnızca $\mathcal{C} = \{i : R_{i\cdot} = \mathbf{1}\}$ üzerinde yapılır.

Kalan örneklem tahmincisi:

$$\hat{\mu}_{CC} = \frac{1}{|\mathcal{C}|}\sum_{i \in \mathcal{C}} X_i$$

**MCAR altında yansızlık:** $E[\hat{\mu}_{CC}] = \mu$ çünkü $P(R_{ij}=0)$ herhangi bir değişkene bağlı değildir.

**MAR/MNAR'da sapma:** $E[\hat{\mu}_{CC}] \neq \mu$ — eksiklik değer büyüklüğüyle ilişkiliyse sistematik sapma oluşur.

**Etkinlik kaybı:** $\text{Var}(\hat{\mu}_{CC}) = \Sigma/|\mathcal{C}|$ ile $\text{Var}(\hat{\mu}_{tam}) = \Sigma/n$ arasındaki fark, kullanılmayan bilgiyi ölçer.

```python
df_result = df.dropna().reset_index(drop=True)
```

Parametre yok. Metadata'da `removed_rows` ve `completion_rate` raporlanır.

---

**M02 — Mevcut Vaka Analizi** (`m02_available_case.py`)  
Varsayım: MCAR | Karmaşıklık: Düşük | Referans: Little & Rubin (2020)

**Matematiksel temel:**

Her $j$ sütunu için mevcut gözlem kümesi $\mathcal{O}_j = \{i : R_{ij}=1\}$ ayrı ayrı tanımlanır:

$$\hat{\mu}_j^{AC} = \frac{1}{n_j}\sum_{i \in \mathcal{O}_j} X_{ij}, \qquad n_j = |\mathcal{O}_j|$$

Atama formülü:

$$\hat{X}_{ij} = \hat{\mu}_j^{AC} \quad \forall\, i \notin \mathcal{O}_j$$

**Parametreler için:**

| `stat` | Formül |
|---|---|
| `mean` | $\hat{\mu}_j = \bar{X}_j^{AC}$ |
| `median` | $\hat{\mu}_j = \text{med}(\{X_{ij}: i \in \mathcal{O}_j\})$ |
| `std` | $\hat{\sigma}_j = \sqrt{\frac{1}{n_j-1}\sum_{i \in \mathcal{O}_j}(X_{ij}-\bar{X}_j)^2}$ |

**M03'ten farkı:** Her sütun bağımsız alt örneklem kullanır. Kovaryans matrisi $\hat{\Sigma}_{jk}$ için $\mathcal{O}_j \cap \mathcal{O}_k$ ortak kümesi kullanılacağından matris pozitif yarı-tanımlı olmayabilir (tutarsızlık riski).

**Parametre:** `stat` — `"mean"` (varsayılan), `"median"`, `"std"`

---

**M03 — Ortalama Atama** (`m03_mean_imputation.py`)  
Varsayım: MCAR | Karmaşıklık: Düşük | Referans: Donders et al. (2006)

**Matematiksel temel:**

**Sayısal sütunlar** için grand mean / medyan ataması:

$$\hat{X}_{ij} = \bar{X}_j = \frac{1}{n_j}\sum_{i \in \mathcal{O}_j} X_{ij} \quad \forall\, i \notin \mathcal{O}_j$$

**Kategorik sütunlar** için mod ataması:

$$\hat{X}_{ij} = \arg\max_c \,|\{i \in \mathcal{O}_j : X_{ij}=c\}|$$

**Varyans küçülmesi:** Ortalama atama sonrası doldurulmuş veri varyansı:

$$\text{Var}(\tilde{X}_j) = \frac{n_j}{n}\,\text{Var}(X_j^{obs})$$

$n_j < n$ olduğundan $\text{Var}(\tilde{X}_j) < \text{Var}(X_j^{obs})$ — varyans **küçülür**.

**Kovaryans bozulması:** Değişkenler arası korelasyon:

$$\hat{\rho}_{jk}^{MI} = \hat{\rho}_{jk}^{obs}\cdot\sqrt{\frac{n_j}{n}\cdot\frac{n_k}{n}} < \hat{\rho}_{jk}^{obs}$$

Atama korelasyonu gerçek korelasyondan küçük çıkar.

**Parametre:** `strategy` — `"mean"` veya `"median"`

---

**M04 — Koşullu Ortalama Atama** (`m04_conditional_mean.py`)  
Varsayım: MAR | Karmaşıklık: Düşük | Referans: Little & Rubin (2020)

**Matematiksel temel:**

$g$'inci grubu belirleyen gruplama değişkeni $Z$ verildiğinde:

$$\hat{X}_{ij} = E[X_j | Z_i = g] = \bar{X}_{j|g} = \frac{\sum_{i' \in \mathcal{O}_j \cap G_g} X_{i'j}}{|\mathcal{O}_j \cap G_g|}$$

Grup boşsa global ortalamaya geri düşülür (fallback):

$$\hat{X}_{ij} = \bar{X}_{j|g} \cdot \mathbf{1}[|\mathcal{O}_j \cap G_g|>0] + \bar{X}_j \cdot \mathbf{1}[|\mathcal{O}_j \cap G_g|=0]$$

**M03'e üstünlüğü:** Grup varyansı $\text{Var}(X_j|Z=g) < \text{Var}(X_j)$ ise koşullu atama daha az varyans küçültmesi yapar.

**Parametreler:** `group_col` (gruplama sütunu), `strategy` — `"mean"` veya `"median"`

---

**M05 — Sıcak Deste Atama** (`m05_hot_deck.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Andridge & Little (2010)

**Matematiksel temel:**

**Sayısal sütunlar — KNN:**

Eksik gözlem $i$ için $k$ en yakın bağışçı $\mathcal{N}_k(i)$ bulunur:

$$d(i, i') = \left[\sum_{j \in \mathcal{O}_i \cap \mathcal{O}_{i'}} (X_{ij}-X_{i'j})^2\right]^{1/2} \quad \text{(Öklid)}$$

Atama (`weights="uniform"`):
$$\hat{X}_{ij} = \frac{1}{k}\sum_{i' \in \mathcal{N}_k(i)} X_{i'j}$$

Atama (`weights="distance"`):
$$\hat{X}_{ij} = \frac{\sum_{i' \in \mathcal{N}_k(i)} w_{i'} X_{i'j}}{\sum_{i' \in \mathcal{N}_k(i)} w_{i'}}, \quad w_{i'} = \frac{1}{d(i,i')}$$

**Kategorik sütunlar — komşu modu:**

$$\hat{X}_{ij}^{cat} = \text{mode}\!\left(\{X_{i'j} : i' \in \mathcal{N}_k(i),\, X_{i'j} \neq \text{NaN}\}\right)$$

**Avantajı:** $\hat{X}_{ij} \in \{X_{i'j} : i' \in \mathcal{O}_j\}$ — gerçek gözlemlenen değerler kullanılır, dağılım şekli korunur.

**Parametreler:** `n_neighbors` $= k$ (varsayılan 5), `weights` — `"uniform"` veya `"distance"`

---

**M06 — Regresyon Atama** (`m06_regression.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Buck (1960)

**Matematiksel temel:**

Her $j$ sütunu için diğer sütunlar özellik olarak kullanılır. OLS modeli:

$$X_j = \mathbf{X}_{-j}\,\boldsymbol{\beta}_j + \varepsilon_j, \quad \varepsilon_j \sim \mathcal{N}(0, \sigma_j^2)$$

Normal denklemlerle tahmin ($\mathcal{O}_j$ üzerinde):

$$\hat{\boldsymbol{\beta}}_j = (\mathbf{X}_{-j,obs}^T\,\mathbf{X}_{-j,obs})^{-1}\mathbf{X}_{-j,obs}^T\,\mathbf{x}_{j,obs}$$

Eksik değerlerin tahmini:

$$\hat{X}_{ij} = \mathbf{x}_{i,-j}\,\hat{\boldsymbol{\beta}}_j \quad \forall\, i \notin \mathcal{O}_j$$

Kategorik özellikler `LabelEncoder` ile tamsayıya çevrilerek $\mathbf{x}_{i,-j}$ vektörüne dahil edilir. Özellik eksikleri özellik medyanlarıyla doldurularak model kurulur.

**Varyans etkisi:** Tüm tahminler regresyon hiper-düzlemi üzerinde olduğundan:
$$\text{Var}(\hat{X}_{j}) \leq \text{Var}(X_j^{obs})$$
M07'den farklı olarak gürültü eklenmez.

---

**M07 — Stokastik Regresyon Atama** (`m07_stochastic_reg.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Heitjan & Little (1991)

**Matematiksel temel:**

M06 ile özdeş OLS modeli; fark son atama adımında:

$$\hat{X}_{ij} = \mathbf{x}_{i,-j}\,\hat{\boldsymbol{\beta}}_j + \varepsilon_i, \quad \varepsilon_i \overset{iid}{\sim} \mathcal{N}(0,\, \hat{\sigma}_j^2 \cdot \lambda^2)$$

Artık standart sapması:

$$\hat{\sigma}_j = \sqrt{\frac{1}{n_j-p}\sum_{i \in \mathcal{O}_j}(X_{ij} - \mathbf{x}_{i,-j}\hat{\boldsymbol{\beta}}_j)^2}$$

**Varyans korunması:** $\text{Var}(\hat{X}_{ij}^{stoch}) = \text{Var}(\mathbf{x}_{i,-j}\hat{\boldsymbol{\beta}}_j) + \hat{\sigma}_j^2\lambda^2 \approx \text{Var}(X_j)$ — varyans bozulması düzelir.

**Parametreler:** `noise_scale` $= \lambda$ (varsayılan 1.0), `random_seed`

---

### KATEGORİ 2: ÇOKLU ATAMA VE EM AİLESİ (M08–M22)

---

**M08 — Çoklu Atama** (`m08_multiple_imp.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Rubin (1987)

**Matematiksel temel:**

$M$ bağımsız doldurulmuş veri seti $\{X^{(m)}\}_{m=1}^M$ üretilir. Her set için `IterativeImputer(BayesianRidge, sample_posterior=True, random_state=seed+m)` kullanılır.

**Rubin Birleştirme Kuralları:**

Birleşik tahmin:
$$\bar{Q} = \frac{1}{M}\sum_{m=1}^{M}\hat{Q}^{(m)}$$

İçi varyans (ortalama):
$$\bar{W} = \frac{1}{M}\sum_{m=1}^{M}\hat{U}^{(m)}$$

Arası varyans:
$$B = \frac{1}{M-1}\sum_{m=1}^{M}(\hat{Q}^{(m)} - \bar{Q})^2$$

Toplam belirsizlik:
$$T = \bar{W} + \underbrace{\left(1 + \frac{1}{M}\right)B}_{\text{eksiklik belirsizliği}}$$

Serbestlik derecesi (Barnard-Rubin):
$$\nu = (M-1)\left(1 + \frac{\bar{W}}{(1+M^{-1})B}\right)^2$$

**Eksiklik oranı:** $\lambda = (1+M^{-1})B / T$ — mevcut veriden elde edilemeyen bilgi oranı.

**Parametreler:** `M` (varsayılan 5), `max_iter` (varsayılan 10), `random_seed`

---

**M09 — EM Algoritması** (`m09_em_algorithm.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Dempster, Laird & Rubin (1977)

**Matematiksel temel:**

$X \sim \mathcal{N}_p(\mu, \Sigma)$ varsayımı. Tamamlanmış veri log-olabilirliği:

$$\ell_c(\theta) = -\frac{n}{2}\log|\Sigma| - \frac{1}{2}\sum_{i=1}^{n}(X_i-\mu)^T\Sigma^{-1}(X_i-\mu)$$

**E-Adımı** — eksik değerlerin koşullu beklentisi:

Satır $i$ için $m_i = \{j: R_{ij}=0\}$, $o_i = \{j: R_{ij}=1\}$ bölüntüsü:

$$E[X_{im_i}|X_{io_i}, \mu^{(t)}, \Sigma^{(t)}] = \mu_{m_i} + \Sigma_{m_i o_i}\Sigma_{o_i o_i}^{-1}(X_{io_i}-\mu_{o_i})$$

$$E[X_{im_i}X_{im_i}^T|X_{io_i}] = \Sigma_{m_i m_i} - \Sigma_{m_i o_i}\Sigma_{o_i o_i}^{-1}\Sigma_{o_i m_i} + E[X_{im_i}]E[X_{im_i}]^T$$

**M-Adımı** — parametrelerin güncellenmesi:

$$\mu^{(t+1)} = \frac{1}{n}\sum_{i=1}^{n}E^{(t)}[X_i]$$

$$\Sigma^{(t+1)} = \frac{1}{n}\sum_{i=1}^{n}\left(E^{(t)}[X_iX_i^T] - \mu^{(t+1)}\mu^{(t+1)T}\right)$$

**Durdurma:** $\max_j|\mu_j^{(t+1)} - \mu_j^{(t)}| < \text{tol}$

**Parametreler:** `max_iter` (varsayılan 100), `tol` (varsayılan 1e-3)

---

**M10 — FIML** (`m10_fiml.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Arbuckle (1996)

**Matematiksel temel:**

Her gözlem $i$ için yalnızca gözlemlenen alt kümenin olabilirliği:

$$\ell_i(\theta) = -\frac{k_i}{2}\log(2\pi) - \frac{1}{2}\log|\Sigma_{o_io_i}| - \frac{1}{2}(X_{io_i}-\mu_{o_i})^T\Sigma_{o_io_i}^{-1}(X_{io_i}-\mu_{o_i})$$

$k_i = |o_i|$ gözlemlenen değişken sayısı.

Toplam gözlemlenen veri log-olabilirliği:

$$\ell_{FIML}(\theta) = \sum_{i=1}^{n}\ell_i(\theta)$$

**Optimizasyon:** L-BFGS-B ile $(\mu, \text{vech}(\Sigma))$ maksimize edilir.

Atama: parametreler tahmin edildikten sonra M09 E-adımıyla koşullu beklenti hesaplanır.

**Parametreler:** `max_iter` (varsayılan 200), `tol` (varsayılan 1e-4)

---

**M11 — Bayesian Eksik Veri Modeli** (`m11_bayesian.py`)  
Varsayım: MAR/MNAR | Karmaşıklık: Çok Yüksek | Referans: Gelman et al. (2013)

**Matematiksel temel:**

Önsel dağılımlar:

$$\mu_j \sim \mathcal{N}(\hat{\mu}_j^{obs},\, \hat{\sigma}_j^{2,obs}), \qquad \sigma_j \sim \text{HalfNormal}(\hat{\sigma}_j^{obs})$$

Gözlem modeli (PyMC):

$$X_{ij} \sim \mathcal{N}(\mu_j, \sigma_j^2), \quad i \in \mathcal{O}_j$$

Sonsal dağılım (NUTS örneklemesi):

$$P(\mu, \sigma | X_{obs}) \propto P(X_{obs}|\mu,\sigma)\,P(\mu)\,P(\sigma)$$

Atama — sonsal örneklerin ortalaması:

$$\hat{X}_{ij} = E_{\text{post}}[\mu_j] + E_{\text{post}}[\sigma_j] \cdot 0 \approx \frac{1}{D}\sum_{d=1}^{D}X_{ij}^{(d)}$$

**Fallback (PyMC yoksa)** — koşullu MVN örneklemesi:

$$X_{im_i}^{(t)} \sim \mathcal{N}\!\left(\mu_{m_i|o_i}^{(t)}, \Sigma_{m_i m_i \cdot o_i}^{(t)}\right)$$

**Parametreler:** `n_draws` (varsayılan 500), `n_tune` (varsayılan 500), `chains` (varsayılan 1), `target_accept` (varsayılan 0.90)

---

**M12 — Gibbs Örneklemesi** (`m12_gibbs.py`)  
Varsayım: MAR | Karmaşıklık: Çok Yüksek | Referans: Gelfand & Smith (1990)

**Matematiksel temel:**

MVN tam koşullu dağılımı — $j$'inci değişken tüm diğerleri verildiğinde:

$$X_{ij}|X_{i,-j}, \mu, \Sigma \sim \mathcal{N}\!\left(\mu_{j|-j}^{(i)},\, \sigma_{j|-j}^2\right)$$

Koşullu ortalama ve varyans:

$$\mu_{j|-j}^{(i)} = \mu_j + \Sigma_{j,-j}\Sigma_{-j,-j}^{-1}(X_{i,-j} - \mu_{-j})$$

$$\sigma_{j|-j}^2 = \Sigma_{jj} - \Sigma_{j,-j}\Sigma_{-j,-j}^{-1}\Sigma_{-j,j}$$

**Algoritma** (her iterasyon $t$):

$$\forall j \in m_i: \quad X_{ij}^{(t)} \sim \mathcal{N}\!\left(\mu_{j|-j}^{(i,t)},\, \sigma_{j|-j}^{2,(t)}\right)$$

**Atama** (burn-in'den sonra):

$$\hat{X}_{ij} = \frac{1}{T-b}\sum_{t=b+1}^{T} X_{ij}^{(t)}$$

**Parametreler:** `n_iter` $=T$ (varsayılan 1000), `burn_in` $=b$ (varsayılan 200), `random_seed`

---

**M13 — Veri Büyütme** (`m13_data_augmentation.py`)  
Varsayım: MAR | Karmaşıklık: Çok Yüksek | Referans: Tanner & Wong (1987)

**Matematiksel temel:**

Her döngü $t$ iki adım:

**P-Adımı** — parametreler sonsal dağılımdan örneklenir:

Wishart önsel: $\Sigma^{-1} \sim \mathcal{W}_p(n+p+1,\; n\hat{S})$; yaklaşım:

$$\Sigma^{(t)} \approx \left[\mathbf{L}\,\mathbf{Z}_{(p \times \nu)}\right]^{-T}\left[\mathbf{L}\,\mathbf{Z}_{(p \times \nu)}\right]^{-1}, \quad \mathbf{Z} \sim \mathcal{N}(0, I)$$

Normal önsel:

$$\mu^{(t)} \sim \mathcal{N}\!\left(\bar{X}^{(t)},\; \Sigma^{(t)}/n\right)$$

**I-Adımı** — eksikler koşullu dağılımdan örneklenir:

$$X_{im_i}^{(t)} \sim \mathcal{N}\!\left(\mu_{m_i} + \Sigma_{m_io_i}\Sigma_{o_io_i}^{-1}(X_{io_i}-\mu_{o_i}),\; \Sigma_{m_im_i} - \Sigma_{m_io_i}\Sigma_{o_io_i}^{-1}\Sigma_{o_im_i}\right)$$

**Atama:** $\hat{X}_{ij} = \frac{1}{T-b}\sum_{t=b+1}^{T}X_{ij}^{(t)}$

**Parametreler:** `n_cycles` $=T$ (varsayılan 500), `burn_in` $=b$ (varsayılan 100), `random_seed`

---

**M14 — Monoton Eksiklik Modelleri** (`m14_monotone.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Little & Rubin (2020)

**Matematiksel temel:**

Monoton örüntü: sütunlar $\text{miss}_1 \leq \text{miss}_2 \leq \cdots \leq \text{miss}_p$ sırasında — eğer $R_{ij}=0$ ise $R_{ij'}=0 \;\forall j' > j$.

Sıralı OLS zinciri: her $j$ sütunu için önceki dolu sütunları $\mathbf{X}_{<j}^{full}$ özellik kullanılır:

$$X_j = \mathbf{X}_{<j}^{full}\,\boldsymbol{\beta}_j + \varepsilon_j$$

$$\hat{\boldsymbol{\beta}}_j = (\mathbf{X}_{<j,obs}^{full})^+\mathbf{x}_{j,obs}$$

Stokastik seçenek (`stochastic=True`):

$$\hat{X}_{ij} = \mathbf{x}_{i,<j}\hat{\boldsymbol{\beta}}_j + \varepsilon_i, \quad \varepsilon_i \sim \mathcal{N}(0, \hat{\sigma}_j^2)$$

Özellik bulunamazsa: $\hat{X}_{ij} = \text{med}(X_{j,obs})$

**Parametre:** `stochastic` (varsayılan False)

---

**M15 — Çok Değişkenli Normal Model (MVN)** (`m15_mvn.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Schafer (1997)

**Matematiksel temel:**

**Faz 1 — EM ile parametre tahmini** (M09 ile özdeş, 100 iterasyon, tol=1e-4):

$$(\hat{\mu}^{EM}, \hat{\Sigma}^{EM}) = \arg\max_{\mu,\Sigma}\, \ell_{FIML}(\mu,\Sigma)$$

**Faz 2 — koşullu MVN örneklemesi** ($d = 1,\ldots,n_{draws}$):

$$X_{im_i}^{(d)} \sim \mathcal{N}\!\left(\hat{\mu}_{m_i|o_i}^{(i)},\; \hat{\Sigma}_{m_im_i\cdot o_i}\right)$$

Koşullu kovaryans:

$$\hat{\Sigma}_{m_im_i\cdot o_i} = \hat{\Sigma}_{m_im_i} - \hat{\Sigma}_{m_io_i}\hat{\Sigma}_{o_io_i}^{-1}\hat{\Sigma}_{o_im_i}$$

Atama:

$$\hat{X}_{ij} = \frac{1}{n_{draws}}\sum_{d=1}^{n_{draws}}X_{im_i}^{(d)}$$

**Parametreler:** `n_draws` (varsayılan 1), `random_seed`

---

**M16 — Sweep Operatörü** (`m16_sweep.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Beaton (1964)

**Matematiksel temel:**

$k$'inci sütun-satır üzerinde Sweep $\text{SWP}[k]$, $(p+1)\times(p+1)$ augmented matrisi $A$ üzerinde:

$$\text{SWP}[k](A): \quad a_{kk}' = \frac{1}{a_{kk}}, \quad a_{ki}' = \frac{a_{ki}}{a_{kk}}, \quad a_{jk}' = -\frac{a_{jk}}{a_{kk}}, \quad a_{ji}' = a_{ji} - \frac{a_{jk}a_{ki}}{a_{kk}}$$

Augmented kovaryans matrisi $A_{(p+1)\times(p+1)}$:

$$A = \begin{bmatrix} \Sigma + \mu\mu^T & \mu \\ \mu^T & 1 \end{bmatrix}$$

Gözlemlenen değişkenler $o_i$ üzerinde Sweep uygulandıktan sonra eksik değerler:

$$\hat{X}_{im_i} = A'_{m_i, p+1} + A'_{m_i, o_i}\, X_{io_i}$$

İkinci terim regresyon katsayısı, birinci terim kesişim noktasıdır.

Parametre gerektirmez.

---

**M17 — ECM Algoritması** (`m17_ecm.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Meng & Rubin (1993)

**Matematiksel temel:**

EM'de M-adımı birden fazla **CM-adımına** bölünür. $\theta = (\mu, \Sigma)$ için:

**E-Adımı** (M09 ile aynı):

$$Q(\theta|\theta^{(t)}) = E_{\theta^{(t)}}[\ell_c(\theta)|X_{obs}]$$

**CM-1:** $\mu$ güncellenir, $\Sigma$ sabit:

$$\mu^{(t+1)} = \arg\max_\mu Q(\theta|\theta^{(t)}) = \frac{1}{n}\sum_i E_{\theta^{(t)}}[X_i|X_{io_i}]$$

**CM-2:** $\Sigma$ güncellenir, $\mu^{(t+1)}$ sabit:

$$\Sigma^{(t+1)} = \frac{1}{n}\sum_i E_{\theta^{(t)}}[(X_i-\mu^{(t+1)})(X_i-\mu^{(t+1)})^T|X_{io_i}]$$

Monoton yakınsama: $Q(\theta^{(t+1)}|\theta^{(t)}) \geq Q(\theta^{(t)}|\theta^{(t)})$ garantilidir.

**Parametreler:** `max_iter` (varsayılan 100), `tol` (varsayılan 1e-4)

---

**M18 — ECME Algoritması** (`m18_ecme.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Liu & Rubin (1994)

**Matematiksel temel:**

$t_\nu(\mu,\Sigma)$ çok değişkenli t-dağılımı.

**E-Adımı** — t-ağırlıkları:

$$w_i^{(t)} = E[u_i|X_{io_i}, \mu^{(t)}, \Sigma^{(t)}] = \frac{\nu + k_i}{\nu + d_i^2}$$

Mahalanobis mesafesi:

$$d_i^2 = (X_{io_i}-\mu_{o_i}^{(t)})^T(\Sigma_{o_io_i}^{(t)})^{-1}(X_{io_i}-\mu_{o_i}^{(t)})$$

**CM-1** (gözlemlenen veri olabilirliğini maksimize eder):

$$\mu^{(t+1)} = \frac{\sum_i w_i^{(t)} \tilde{X}_i^{(t)}}{\sum_i w_i^{(t)}}$$

**CM-2:**

$$\Sigma^{(t+1)} = \frac{1}{n}\sum_i w_i^{(t)}\,(\tilde{X}_i^{(t)}-\mu^{(t+1)})(\tilde{X}_i^{(t)}-\mu^{(t+1)})^T$$

$\tilde{X}_i^{(t)}$: mevcut iterasyonda M09 E-adımı ile doldurulmuş satır.

**Atama:** CM-adımları sonrasında koşullu beklentiyle eksik değerler atanır.

**Parametreler:** `max_iter` (varsayılan 100), `nu` $=\nu$ (varsayılan 5.0), `tol` (varsayılan 1e-4)

---

**M19 — PX-EM Algoritması** (`m19_pxem.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Liu, Rubin & Wu (1998)

**Matematiksel temel:**

Parametre genişletme: orijinal model $\{X|\mu,\Sigma\}$ yerine genişletilmiş model $\{X|\mu, \alpha\Sigma\}$ ile çalışılır ($\alpha > 1$).

**PX-E-Adımı:**

$$E\left[X_{im_i}|X_{io_i}, \mu, \alpha\Sigma\right] = \mu_{m_i} + \alpha\Sigma_{m_io_i}(\alpha\Sigma_{o_io_i})^{-1}(X_{io_i}-\mu_{o_i})$$

$\alpha$ sadeleştiğinden:

$$= \mu_{m_i} + \Sigma_{m_io_i}\Sigma_{o_io_i}^{-1}(X_{io_i}-\mu_{o_i})$$

**PX-M-Adımı:** genişletilmiş parametreler güncellenir, sonra orijinal uzaya geri iz düşürme:

$$\mu^{(t+1)} = \bar{X}^{imp,t}, \qquad \Sigma^{(t+1)} = \frac{1}{\alpha}\,\hat{\Sigma}^{imp,t}$$

**Hızlanma mekanizması:** $\alpha > 1$ Fisher bilgi matrisinin koşul sayısını azaltır → daha büyük adımlar → daha hızlı yakınsama.

**Parametreler:** `max_iter` (varsayılan 100), `tol` (varsayılan 1e-4), `alpha` $=\alpha$ (varsayılan 1.1)

---

**M20 — Bootstrap Standart Hataları** (`m20_bootstrap_se.py`)  
Varsayım: MCAR/MAR | Karmaşıklık: Yüksek | Referans: Efron (1994)

**Matematiksel temel:**

$B$ bootstrap örneği: $X^{*b} = \{X_{I_1^b},\ldots,X_{I_n^b}\}$, $I_k^b \overset{iid}{\sim} \text{Uniform}\{1,\ldots,n\}$

Her $b$'de `IterativeImputer(BayesianRidge)` ile atama yapılır:

$$\bar{X}^{*b} = \frac{1}{n}\sum_{i=1}^{n}\hat{X}_i^{*b}$$

Bootstrap standart hatası:

$$\widehat{SE}_{boot,j} = \sqrt{\frac{1}{B-1}\sum_{b=1}^{B}\left(\bar{X}_j^{*b} - \frac{1}{B}\sum_{b'}\bar{X}_j^{*b'}\right)^2}$$

**Son atama:** tam veri üzerinde `IterativeImputer` ile yapılır. Bootstrap SE, belirsizlik ölçümü olarak metadata'ya eklenir.

**Parametreler:** `B` (varsayılan 100), `random_seed`

---

**M21 — Bıçak Çakısı (Jackknife)** (`m21_jackknife.py`)  
Varsayım: MCAR/MAR | Karmaşıklık: Orta | Referans: Quenouille (1949)

**Matematiksel temel:**

$n$ jackknife örneği: $X^{(i)} = X \setminus \{X_i\}$ (birer bırakma):

$$\hat{\theta}^{(i)} = \frac{1}{n-1}\sum_{i' \neq i}\hat{X}_{i',j}^{JK}$$

Jackknife standart hatası:

$$\widehat{SE}_{jack,j} = \sqrt{\frac{n-1}{n}\sum_{i=1}^{n}\left(\hat{\theta}^{(i)}_j - \bar{\hat{\theta}}_j\right)^2}$$

Sapma tahmini (Quenouille):

$$\hat{B}_j = (n-1)\left(\bar{\hat{\theta}}_j - \hat{\theta}_{full,j}\right)$$

**Son atama:** tam veri üzerinde `IterativeImputer` ile yapılır. `max_rows` ile örneklem kısıtı uygulanır ($n$ büyüdükçe $O(n^2)$ hesaplama).

**Parametre:** `max_rows` (varsayılan 200)

---

**M22 — MICE** (`m22_mice.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: van Buuren & Groothuis-Oudshoorn (2011)

**Matematiksel temel:**

Zincirlenmiş koşullu dağılımlar: her değişken $j$ için ayrı model $f_j$:

$$P(X_j | X_{-j}) = f_j(X_j | X_{-j}; \psi_j)$$

**Bir döngü** (değişken $j = 1,\ldots,p$ sırasıyla):

$$X_{ij}^{(t+1)} \sim P(X_j | X_{-j}^{(t)}, X_{i,-j}^{(t)})$$

$M$ tamamlanmış veri seti (Random Forest ile, ya da fallback BayesianRidge ile) ve Rubin birleşimi:

$$\hat{X}_{ij} = \frac{1}{M}\sum_{m=1}^{M} X_{ij}^{(m)}$$

**miceforest** (yüklüyse): MICE by random forests — her değişken için Random Forest modeli:

$$P(X_j|X_{-j}) \approx \hat{f}_j^{RF}(X_{-j})$$

Ağaç örneklemesi posterior belirsizliği yansıtır.

**Parametreler:** `M` (varsayılan 5), `max_iter` (varsayılan 5), `random_seed`

---

### KATEGORİ 3: REGRESYON TABANLI (M23–M24)

---

**M23 — Eksik Kovaryatlı Doğrusal Regresyon** (`m23_linear_missing_cov.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Little (1992)

**Matematiksel temel:**

İki aşamalı süreç:

**Aşama 1 — kovaryat ataması** (`IterativeImputer`, M09 temelli):

$$\hat{X}_{ij}^{cov} = E[X_j|X_{-j};\hat{\theta}] \quad \forall\, j \neq j^*,\; i \notin \mathcal{O}_j$$

**Aşama 2 — hedef ataması** (OLS, doldurulmuş kovaryatlar üzerinde):

$$Y = \mathbf{X}_{-j^*}\boldsymbol{\beta} + \varepsilon, \quad \hat{\boldsymbol{\beta}} = (\tilde{\mathbf{X}}_{-j^*}^T\tilde{\mathbf{X}}_{-j^*})^{-1}\tilde{\mathbf{X}}_{-j^*}^T Y_{obs}$$

$$\hat{Y}_i = \tilde{\mathbf{x}}_{i,-j^*}\hat{\boldsymbol{\beta}} \quad \forall\, i \notin \mathcal{O}_{j^*}$$

Bu prosedür Ibrahim (1990) EM algoritmasının özel bir halidir.

**Parametreler:** `target_col` (boş → son sayısal sütun), `max_iter` (varsayılan 10)

---

**M24 — Eksik Verili Lojistik Regresyon** (`m24_logistic.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Ibrahim (1990)

**Matematiksel temel:**

İkili kategorik hedef $Y \in \{0,1\}$ için logit modeli:

$$\log\frac{P(Y_i=1|\mathbf{x}_i)}{P(Y_i=0|\mathbf{x}_i)} = \mathbf{x}_i^T\boldsymbol{\beta}$$

$$P(Y_i=1|\mathbf{x}_i) = \sigma(\mathbf{x}_i^T\boldsymbol{\beta}) = \frac{1}{1+e^{-\mathbf{x}_i^T\boldsymbol{\beta}}}$$

L2 penaltılı log-olabilirlik:

$$\ell(\boldsymbol{\beta}) = \sum_{i \in \mathcal{O}_{j^*}}\left[Y_i\log\sigma(\mathbf{x}_i^T\boldsymbol{\beta}) + (1-Y_i)\log(1-\sigma(\mathbf{x}_i^T\boldsymbol{\beta}))\right] - \frac{1}{2C}\|\boldsymbol{\beta}\|^2$$

Çok sınıflı durumda One-vs-Rest ile genelleştirilir; `LabelEncoder` ile $\{0,1,\ldots,K-1\}$'e dönüştürülür.

**Parametreler:** `target_col` (boş → ilk kategorik sütun), `max_iter_em` (varsayılan 10), `C` (varsayılan 1.0)

---

### KATEGORİ 4: ZAMAN SERİSİ (M25–M27)

---

**M25 — Boylamsal / Tekrarlı Ölçüm** (`m25_longitudinal.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Laird & Ware (1982)

**Matematiksel temel:**

Dört alt yöntem:

**LOCF** (Last Observation Carried Forward):

$$\hat{X}_{it_k} = X_{i,t_{k^*}}, \quad t_{k^*} = \max\{t < t_k : R_{it}=1\}$$

**BOCF** (Baseline Observation Carried Forward):

$$\hat{X}_{it_k} = X_{i,t_1}, \quad t_1 = \min\{t : R_{it}=1\}$$

**Doğrusal interpolasyon:**

Ardışık mevcut gözlemler $t_a < t_k < t_b$ arasında:

$$\hat{X}_{it_k} = X_{i,t_a} + \frac{t_k - t_a}{t_b - t_a}(X_{i,t_b} - X_{i,t_a})$$

**Karma model** (LME yaklaşımı): zaman ve kovaryatlar bağımsız değişken:

$$X_{it} = \beta_0 + \beta_1 t + \sum_{k}\beta_{k+1}Z_{itk} + b_i + \varepsilon_{it}, \quad b_i \sim \mathcal{N}(0,\tau^2), \quad \varepsilon_{it} \sim \mathcal{N}(0,\sigma^2)$$

Uygulamada `LinearRegression` ile OLS yaklaşımı kullanılır.

**Parametreler:** `method` (`locf`/`bocf`/`linear_interpolation`/`mixed_model`), `id_col`, `time_col`

---

**M26 — Zaman Serisi İnterpolasyon** (`m26_timeseries.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Harvey (1990)

**Matematiksel temel:**

7 interpolasyon yöntemi:

| Yöntem | Formül |
|---|---|
| `linear` | $\hat{X}_{t_k} = X_{t_a} + \frac{t_k-t_a}{t_b-t_a}(X_{t_b}-X_{t_a})$ |
| `quadratic` | Lagrange polinom derecesi 2: $\hat{X}(t) = \sum_{j=0}^2 X_{t_j}\prod_{m \neq j}\frac{t-t_m}{t_j-t_m}$ |
| `cubic` | Derecesi 3 Lagrange polinom |
| `spline` | Parçalı kübik: $\hat{X}(t) = a_k + b_k(t-t_k) + c_k(t-t_k)^2 + d_k(t-t_k)^3$ |
| `akima` | Salınıma dayanıklı yerel kübik spline (Akima 1970) |
| `locf` | $\hat{X}_{t_k} = X_{t_{k^*}}$ (son mevcut değer) |
| `arima` | ARIMA(1,0,0): $X_t = \phi X_{t-1} + \varepsilon_t$, $\varepsilon_t \sim \mathcal{N}(0,\sigma^2)$; bir adım ileriye tahmin |

**Parametreler:** `method` (varsayılan `"linear"`), `order` (spline derecesi, varsayılan 3)

---

**M27 — Kalman Filtresi** (`m27_kalman.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Kalman (1960)

**Matematiksel temel:**

Skaler durum-uzay modeli (rastsal yürüyüş + gözlem gürültüsü):

$$x_t = x_{t-1} + w_t, \quad w_t \sim \mathcal{N}(0, Q)$$

$$y_t = x_t + v_t, \quad v_t \sim \mathcal{N}(0, R)$$

**İleri geçiş (Kalman filtresi):**

Tahmin adımı:

$$x_{t|t-1} = x_{t-1|t-1}, \qquad P_{t|t-1} = P_{t-1|t-1} + Q$$

Güncelleme adımı (gözlem varsa, $R_{it}=1$):

$$K_t = \frac{P_{t|t-1}}{P_{t|t-1}+R}, \quad x_{t|t} = x_{t|t-1} + K_t(y_t - x_{t|t-1}), \quad P_{t|t} = (1-K_t)P_{t|t-1}$$

Gözlem eksikse ($R_{it}=0$): $K_t=0$, $x_{t|t}=x_{t|t-1}$, $P_{t|t}=P_{t|t-1}$

**Geri geçiş (Rauch-Tung-Striebel düzeltici):**

$$G_t = \frac{P_{t|t}}{P_{t+1|t}}, \quad x_{t|T} = x_{t|t} + G_t(x_{t+1|T} - x_{t+1|t})$$

Optimal doğrusal tahmin: $E[x_t|y_{1:T}]$ minimize eder $E[(x_t - \hat{x}_t)^2]$.

**Parametreler:** `target_col`, `transition_var` $=Q$ (varsayılan 1.0), `observation_var` $=R$ (varsayılan 1.0)

---

### KATEGORİ 5: SAĞLAMLIK VE ÖLÇÜM HATASI (M28–M33)

---

**M28 — Ölçüm Hatası Modeli** (`m28_measurement_error.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Carroll et al. (2006)

**Matematiksel temel:**

Klasik ölçüm hatası modeli:

$$W_j = X_j + U_j, \quad U_j \sim \mathcal{N}(0, \sigma_u^2), \quad X_j \perp U_j$$

Bu durumda gözlemlenen varyans: $\sigma_W^2 = \sigma_X^2 + \sigma_u^2$

**SIMEX zayıflama düzeltmesi:**

Zayıflama faktörü:

$$\lambda_j = \frac{\sigma_{X_j}^2}{\sigma_{X_j}^2 + \sigma_u^2}$$

Düzeltilmiş değer (atama hatası giderilmiş):

$$\hat{X}_{ij}^{corr} = \bar{X}_j + \frac{\hat{X}_{ij}^{imp} - \bar{X}_j}{\lambda_j}$$

Bu formül, ortalamayla geriye çekilen (attenuated) tahminleri orijinal ölçeğe taşır.

**Parametreler:** `sigma_u` $=\sigma_u$ (varsayılan 0.1), `max_iter` (varsayılan 10)

---

**M29 — Robust t-Dağılımı** (`m29_robust_t.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Liu & Rubin (1995)

**Matematiksel temel:**

$X \sim t_\nu(\mu, \Sigma)$ — çok değişkenli t-dağılımı. Karışım gösterimi:

$$X_i | u_i \sim \mathcal{N}(\mu, \Sigma/u_i), \quad u_i \sim \chi^2_\nu/\nu$$

**E-Adımı** — ağırlık beklentileri:

$$\hat{u}_i = E[u_i|X_i, \mu, \Sigma] = \frac{\nu + p}{\nu + d_i^2}$$

$$d_i^2 = (X_i - \mu)^T\Sigma^{-1}(X_i - \mu) \quad \text{(Mahalanobis)}$$

Küçük $d_i^2$ (merkezdeki gözlem) → $\hat{u}_i \approx 1$; büyük $d_i^2$ (aykırı değer) → $\hat{u}_i \ll 1$ → az ağırlık.

**M-Adımı:**

$$\mu^{(t+1)} = \frac{\sum_i \hat{u}_i \tilde{X}_i}{\sum_i \hat{u}_i}, \qquad \Sigma^{(t+1)} = \frac{1}{n}\sum_i \hat{u}_i(\tilde{X}_i - \mu^{(t+1)})(\tilde{X}_i - \mu^{(t+1)})^T$$

**I-Adımı:** koşullu beklentiyle eksik değer ataması (M09 E-adımıyla özdeş, $\mu^{(t+1)}, \Sigma^{(t+1)}$ kullanılarak).

**Parametreler:** `nu` $=\nu$ (varsayılan 4.0), `max_iter` (varsayılan 100), `tol` (varsayılan 1e-4)

---

**M30 — Uyarlanabilir Sağlam Tahmin** (`m30_adaptive_robust.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Huber (1981)

**Matematiksel temel:**

Her sütun için sağlam konum tahmincisi, eksiklere atanır.

**Huber M-tahmincisi** (iteratif ağırlıklı ortalama):

$$\hat{\mu}_{Huber} = \frac{\sum_i \psi_k(r_i)\,X_i}{\sum_i \psi_k'(r_i)}, \quad r_i = \frac{X_i - \hat{\mu}}{\hat{\sigma}}$$

$\psi_k$ Huber etki fonksiyonu:

$$\psi_k(r) = \begin{cases} r & |r| \leq k \\ k \cdot \text{sgn}(r) & |r| > k \end{cases}, \quad \hat{\sigma} = \frac{\text{MAD}}{0.6745}$$

**Medyan-MAD:** $\hat{\mu} = \text{med}(X_j^{obs})$ — dökülme noktası 50%.

**Kırpılmış ortalama** ($\alpha$ oranında kırpma):

$$\hat{\mu}_{trim} = \frac{1}{n_j - 2\lfloor\alpha n_j\rfloor}\sum_{i=\lfloor\alpha n_j\rfloor+1}^{n_j-\lfloor\alpha n_j\rfloor} X_{(i)}$$

**Winsorize:** $X_{(i)} \leftarrow \max(X_{(\lceil\alpha n\rceil)}, \min(X_i, X_{(n-\lceil\alpha n\rceil)}))$, sonra ortalama.

**Parametreler:** `estimator` (varsayılan `"huber"`), `k` (varsayılan 1.35), `trim_pct` (varsayılan 0.05)

---

**M31 — Çapraz Tablo Modeli** (`m31_contingency.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Little & Rubin (2020)

**Matematiksel temel:**

Kategorik değişken $X_j \in \{c_1,\ldots,c_K\}$ için gözlemlenen frekans dağılımı:

$$\hat{p}_{jk} = \frac{|\{i \in \mathcal{O}_j : X_{ij}=c_k\}|}{n_j}, \quad k=1,\ldots,K$$

**Orantısal atama:** $\hat{X}_{ij} \sim \text{Categorical}(\hat{p}_{j1},\ldots,\hat{p}_{jK})$

**Mod ataması:** $\hat{X}_{ij} = \arg\max_k \hat{p}_{jk}$

**Uniform atama:** $\hat{X}_{ij} \sim \text{Uniform}\{c_1,\ldots,c_K\}$, yani $\hat{p}_{jk} = 1/K$

Sayısal sütunlar için medyan: $\hat{X}_{ij} = \text{med}(X_{j,obs})$.

**Parametre:** `strategy` (varsayılan `"proportional"`)

---

**M32 — Log-Doğrusal Model** (`m32_loglinear.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Bishop, Fienberg & Holland (1975)

**Matematiksel temel:**

Çok boyutlu çapraz tablo için Poisson log-doğrusal model:

$$\log E[n_{ij\ldots}] = \lambda + \lambda_i^A + \lambda_j^B + \lambda_{ij}^{AB} + \cdots$$

**Add-1 smoothing** (Laplace düzeltmesi) ile gözlemlenen log-frekanslardan olasılık:

$$\tilde{p}_{jk} = \frac{e^{\log(n_{jk}+1)}}{\sum_{k'}e^{\log(n_{jk'}+1)}} = \frac{n_{jk}+1}{\sum_{k'}(n_{jk'}+1)}$$

Bu Laplace düzeltmesi sıfır frekanslı kategorilere sıfır olmayan olasılık verir.

Atama: $\hat{X}_{ij} \sim \text{Categorical}(\tilde{p}_{j1},\ldots,\tilde{p}_{jK})$

Sayısal sütunlar: `IterativeImputer(max_iter, tol)` ile doldurulur.

**Parametreler:** `max_iter` (varsayılan 50), `tol` (varsayılan 1e-4)

---

**M33 — Genel Konum Modeli** (`m33_general_location.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Little & Schluchter (1985)

**Matematiksel temel:**

Karma tip veri: $X = (Y, Z)$ — $Y$ sayısal, $Z$ kategorik.

**Teorik model:** $Z$'nin her $g$'inci kategorik kombinasyonu için ayrı MVN:

$$Y | Z=g \sim \mathcal{N}(\mu_g, \Sigma_g)$$

**Uygulama:**

Kategorikler `LabelEncoder` → grup anahtarı $g_i = f(Z_i)$

$$\hat{Y}_{ij} = E[Y_j|g_i] = \bar{Y}_{j|g_i} = \frac{\sum_{i' \in \mathcal{O}_j \cap G_{g_i}} Y_{i'j}}{|\mathcal{O}_j \cap G_{g_i}|}$$

Grup boşsa global ortalamaya fallback.

Kategorik atama: $\hat{Z}_{ij} \sim \text{Categorical}(\hat{p}_{j1},\ldots,\hat{p}_{jK})$

**Parametre:** `max_iter` (varsayılan 50)

---

### KATEGORİ 6: MNAR VE DUYARLILIK (M34–M38)

---

**M34 — Örüntü Karışım Modeli** (`m34_pattern_mixture.py`)  
Varsayım: MNAR | Karmaşıklık: Yüksek | Referans: Little (1993)

**Matematiksel temel:**

Örüntü $S \in \{obs, mis\}$'e göre karışım modeli:

$$f(Y) = \sum_{s} f(Y|S=s)\,P(S=s)$$

Her grup için ayrı parametreler:

$$Y|S=obs \sim \mathcal{N}(\mu_{obs}, \sigma_{obs}^2), \quad Y|S=mis \sim \mathcal{N}(\mu_{mis}, \sigma_{mis}^2)$$

**Delta tanımlama kısıtı** (identifying restriction):

$$\mu_{mis} = \mu_{obs} + \delta\,\sigma_{obs}$$

Bu kısıt MNAR'ı MAR'a ($\delta=0$) veya belirli MNAR senaryolarına ($\delta \neq 0$) bağlar.

Atama:

$$\hat{X}_{ij} = \bar{X}_{j,obs} + \delta\,\hat{\sigma}_{j,obs} \quad \forall\, i \notin \mathcal{O}_j$$

**Parametreler:** `delta` $=\delta$ (varsayılan 0.0), `target_col`

---

**M35 — Seçim Modeli / Heckman** (`m35_selection_model.py`)  
Varsayım: MNAR | Karmaşıklık: Yüksek | Referans: Heckman (1976)

**Matematiksel temel:**

**Seçim denklemi** (probit):

$$R_i^* = \mathbf{z}_i^T\boldsymbol{\gamma} + \eta_i, \quad \eta_i \sim \mathcal{N}(0,1)$$

$$R_i = \mathbf{1}[R_i^*>0] = \mathbf{1}[\mathbf{z}_i^T\boldsymbol{\gamma} > -\eta_i]$$

$$P(R_i=1|\mathbf{z}_i) = \Phi(\mathbf{z}_i^T\hat{\boldsymbol{\gamma}})$$

**Ters Mills oranı (IMR):**

$$\hat{\lambda}_i = \frac{\phi(\mathbf{z}_i^T\hat{\boldsymbol{\gamma}})}{\Phi(\mathbf{z}_i^T\hat{\boldsymbol{\gamma}})}$$

**Sonuç denklemi** (Heckman düzeltmeli OLS):

$$Y_i = \mathbf{x}_i^T\boldsymbol{\beta} + \rho\sigma\,\hat{\lambda}_i + \varepsilon_i$$

Burada $\rho = \text{Corr}(\varepsilon_i, \eta_i)$ — seçim ve sonuç süreçleri arasındaki korelasyon.

Atama:

$$\hat{Y}_i = \mathbf{x}_i^T\hat{\boldsymbol{\beta}} + \hat{\rho}\hat{\sigma}\,\hat{\lambda}_i \quad \forall\, i \notin \mathcal{O}_{j^*}$$

**Parametre:** `target_col` (boş → ilk sayısal sütun)

---

**M36 — Ortak Parametre Modeli** (`m36_shared_parameter.py`)  
Varsayım: MNAR | Karmaşıklık: Çok Yüksek | Referans: Wu & Carroll (1988)

**Matematiksel temel:**

Gizli değişken $b_i$ hem veri sürecini hem de eksiklik sürecini açıklar:

$$Y_{ij} = \mathbf{x}_{ij}^T\boldsymbol{\beta} + b_i + \varepsilon_{ij}$$

$$\text{logit}\,P(R_{ij}=0) = \alpha_0 + \alpha_1 b_i$$

**Uygulama** (PCA yaklaşımı):

1. $\mathbf{B} = \text{PCA}(\mathbf{X}_{obs}, k)$ — gizli faktör skoru matrisi
2. Her $j$ için $Y_j = \mathbf{B}\boldsymbol{\beta}_j + \varepsilon$ OLS:

$$\hat{\boldsymbol{\beta}}_j = (\mathbf{B}_{obs}^T\mathbf{B}_{obs})^{-1}\mathbf{B}_{obs}^T Y_{j,obs}$$

$$\hat{Y}_{ij} = \mathbf{b}_i^T\hat{\boldsymbol{\beta}}_j \quad \forall\, i \notin \mathcal{O}_j$$

Açıklanan varyans oranı $\{v_k\}$ metadata'ya eklenir.

**Parametreler:** `latent_dim` $=k$ (varsayılan 1), `max_iter` (varsayılan 50)

---

**M37 — Duyarlılık Analizi (Tipping Point)** (`m37_sensitivity.py`)  
Varsayım: MNAR | Karmaşıklık: Orta | Referans: Yan et al. (2009)

**Matematiksel temel:**

Delta-aralık taraması ($\delta$ taraması):

$$\delta_s = -\delta_{max} + s\cdot\frac{2\delta_{max}}{n_{steps}-1}, \quad s=0,1,\ldots,n_{steps}-1$$

Her $\delta_s$ için Pattern Mixture ataması (M34):

$$\hat{X}_{ij}^{(s)} = \bar{X}_{j,obs} + \delta_s\,\hat{\sigma}_{j,obs}$$

**Tipping-point:** $\delta^*$ değerinde sonucun anlamlı değiştiği nokta:

$$\delta^* = \arg\min_\delta \left\{|\hat{\mu}_j(\delta) - \hat{\mu}_j(0)| > \text{threshold}\right\}$$

Çıktı olarak her $\delta_s$ için sütun ortalamaları tabloya eklenir: araştırmacı sonuçların $\delta$'ya ne kadar duyarlı olduğunu değerlendirebilir.

**Parametreler:** `delta_range` $=\delta_{max}$ (varsayılan 2.0), `n_steps` (varsayılan 5)

---

**M38 — Bayesian MNAR Modeli** (`m38_bayesian_mnar.py`)  
Varsayım: MNAR | Karmaşıklık: Çok Yüksek | Referans: Scharfstein et al. (1999)

**Matematiksel temel:**

MNAR seçim modeli — eksikliğin değerin kendisine bağlı olduğu durum:

$$P(R_{ij}=0|X_{ij}, X_{i,-j}) = \sigma(\alpha + \beta X_{ij})$$

**PyMC ile:** önsel dağılımlar:

$$\mu_j \sim \mathcal{N}(0, 10), \quad \sigma_j \sim \text{HalfNormal}(5)$$

Sonsal: NUTS (No-U-Turn Sampler) ile $P(\mu, \sigma | X_{obs})$ örneklenir.

MNAR kayması ile atama:

$$\hat{X}_{ij} = \bar{\mu}_j^{post} + \delta \cdot \bar{\sigma}_j^{post}$$

**Numpy MCMC (fallback — Metropolis-Hastings tarzı):**

Her iterasyon $t$:

$$\mu^{(t)} \sim \mathcal{N}(\bar{X}^{(t-1)}, \Sigma^{(t-1)}/n), \quad X_{im_i}^{(t)} \sim \mathcal{N}(\mu_{m_i|o_i}^{(t)} + \delta\sigma_{m_i}, \Sigma_{m_im_i\cdot o_i}^{(t)})$$

Posterior ortalama (burn-in = $T/2$):

$$\hat{X}_{ij} = \frac{2}{T}\sum_{t=T/2+1}^{T} X_{ij}^{(t)}$$

**Parametreler:** `n_samples` $=T$ (varsayılan 200), `mnar_shift` $=\delta$ (varsayılan 0.5, aralık −3.0–+3.0)

---

### KATEGORİ 7: AĞIRLIKLANDIRMA, TANI VE TEORİK (M39–M49)

---

**M39 — Ters Olasılık Ağırlıklandırma (IPW)** (`m39_ipw.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Robins, Rotnitzky & Zhao (1994)

**Matematiksel temel:**

Gözlenme olasılığı modelinin tahmini (propensity score):

$$\hat{e}_i = P(R_i=1|\mathbf{x}_i) = \sigma(\mathbf{x}_i^T\hat{\boldsymbol{\beta}}_{LR})$$

Stabilize IPW ağırlıkları:

$$\hat{w}_i = \begin{cases} p_R / \hat{e}_i & R_i=1 \\ 0 & R_i=0 \end{cases}, \quad p_R = \frac{1}{n}\sum_{i}R_i$$

Aşırı ağırlık kırpması: $\hat{w}_i \leftarrow \min(\hat{w}_i, Q_{trim}(\hat{w}))$

**IPTW tahmincisi** (hedef sütun ortalaması):

$$\hat{\mu}_{IPW} = \frac{\sum_{i:R_i=1}\hat{w}_i X_{i,j^*}}{\sum_{i:R_i=1}\hat{w}_i}$$

Çift sağlamlık: $\hat{\mu}_{IPW}$ yansızsız eğer propensity modeli **ya da** sonuç modeli doğruysa.

**Parametreler:** `target_col`, `stabilize` (varsayılan True), `trim_quantile` (varsayılan 0.99)

---

**M40 — Tabaka Sonrası Ağırlıklandırma** (`m40_poststratification.py`)  
Varsayım: MCAR/MAR | Karmaşıklık: Düşük | Referans: Little & Vartivarian (2003)

**Matematiksel temel:**

Nüfus $g=1,\ldots,G$ tabakalarına bölünür. Tabakaya özgü ağırlık:

$$\hat{w}_g = \frac{N_g}{N}, \quad N_g = \text{nüfus tabaka büyüklüğü}$$

Ağırlıklı tahminleyici:

$$\hat{\mu}_{PS} = \sum_{g=1}^{G}\hat{w}_g \,\bar{X}_{j,g}^{obs}$$

Uygulama — `strata_col` verilmezse otomatik kartil tabakalar:

$$g_i = \mathbf{1}\left[\bar{X}_{\lfloor n/4\rfloor} \leq X_{i,ref} < \bar{X}_{\lfloor n/4\rfloor+1}\right]$$

Her eksik değer grup ortalamasıyla doldurulur:

$$\hat{X}_{ij} = \bar{X}_{j,g_i}^{obs}$$

**Parametre:** `strata_col` (boş → otomatik kartil gruplar)

---

**M41 — Raking / IPF** (`m41_raking.py`)  
Varsayım: MCAR/MAR | Karmaşıklık: Orta | Referans: Deming & Stephan (1940)

**Matematiksel temel:**

$G$ gruplu IPF döngüsü. Başlangıç: $w_i^{(0)} = 1\;\forall i$.

Iterasyon $t$, grup $g$:

$$w_i^{(t+1)} = w_i^{(t)} \cdot \frac{T_g}{n_g \cdot \sum_{i \in G_g} w_i^{(t)}}, \quad i \in G_g$$

$T_g$ hedef ağırlık toplamı (varsayılan: $n/G$).

Yakınsama: $\max_i |w_i^{(t+1)} - w_i^{(t)}| < \text{tol}$

**Ağırlıklı ortalama atama:**

$$\hat{X}_{ij} = \frac{\sum_{i' \in \mathcal{O}_j}\hat{w}_{i'} X_{i'j}}{\sum_{i' \in \mathcal{O}_j}\hat{w}_{i'}} \quad \forall\, i \notin \mathcal{O}_j$$

**Parametreler:** `max_iter` (varsayılan 50), `tol` (varsayılan 1e-5)

---

**M42 — ANCOVA ile Eksik Sonuç** (`m42_ancova.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Little (1992)

**Matematiksel temel:**

ANCOVA (Kovaryans Analizi) modeli:

$$Y_i = \mu + \tau_{g_i} + \boldsymbol{\gamma}^T\mathbf{Z}_i + \varepsilon_i, \quad \varepsilon_i \sim \mathcal{N}(0,\sigma^2)$$

$\tau_{g_i}$ grup etkisi, $\mathbf{Z}_i$ kovaryat vektörü.

Kovaryatlar `IterativeImputer` ile doldurulur. Sonra OLS:

$$\hat{\boldsymbol{\theta}} = (\mathbf{X}_{cov}^T\mathbf{X}_{cov})^{-1}\mathbf{X}_{cov}^T\mathbf{y}_{obs}$$

$$\hat{Y}_i = \mathbf{x}_{cov,i}^T\hat{\boldsymbol{\theta}} \quad \forall\, i \notin \mathcal{O}_{j^*}$$

$R^2 = 1 - \text{SS}_{res}/\text{SS}_{tot}$ metadata'ya eklenir.

**Parametreler:** `outcome_col`, `max_iter` (varsayılan 50)

---

**M43 — Yates (1933) Eksik Hücre** (`m43_yates.py`)  
Varsayım: MCAR | Karmaşıklık: Düşük | Referans: Yates (1933)

**Matematiksel temel:**

Faktöriyel tasarım: $t$ işlem, $b$ blok. Tek eksik gözlem $y_{rs}$ için SS_hata minimize eden analitik çözüm:

$$\hat{y}_{rs} = \frac{t\,T_r + b\,T_c - G}{(t-1)(b-1)}$$

- $T_r = \sum_{k=1}^{b} y_{rk} - y_{rs}$ ($r$'inci işlemin toplamı, eksik hariç)
- $T_c = \sum_{k=1}^{t} y_{ks} - y_{rs}$ ($s$'inci bloğun toplamı, eksik hariç)
- $G = \sum_{r,c} y_{rc}$ genel toplam (eksik hariç)

**Türetme:** $\partial SS_{hata}/\partial y_{rs} = 0$ koşulundan elde edilir.

**Birden fazla eksik değer:** prosedür iteratif olarak uygulanır (her seferinde bir tane doldurulur).

**Parametreler:** `factor_col`, `block_col` (her ikisi boş → otomatik seçim)

---

**M44 — Kaba/Aralıklı Veri Ataması** (`m44_coarsened.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Heitjan & Rubin (1991)

**Matematiksel temel:**

Değer $X_{ij}$ tam bilinmiyor, yalnızca $a_{ij} \leq X_{ij} \leq b_{ij}$ aralığı biliniyor.

Aralık sınırları:

$$a_{ij} = \bar{X}_j - \frac{w}{2}\hat{\sigma}_j, \qquad b_{ij} = \bar{X}_j + \frac{w}{2}\hat{\sigma}_j$$

Üç atama yöntemi:

**Midpoint:** $\hat{X}_{ij} = \bar{X}_j$ (deterministik, varyans sıfır)

**Uniform çekim:**

$$\hat{X}_{ij} \sim \text{Uniform}[a_{ij}, b_{ij}]$$

**Truncated Normal çekim:**

$$\hat{X}_{ij} \sim \mathcal{N}_{[a,b]}(\bar{X}_j, \hat{\sigma}_j^2), \quad \text{yoğunluk} \propto \phi\!\left(\frac{x-\bar{X}_j}{\hat{\sigma}_j}\right)\mathbf{1}[a_{ij} \leq x \leq b_{ij}]$$

`scipy.stats.truncnorm` ile örneklenir.

**Parametreler:** `method` (varsayılan `"midpoint"`), `interval_width` $=w$ (varsayılan 1.0)

---

**M45 — Sansürleme / Hayatta Kalma Modeli** (`m45_censoring.py`)  
Varsayım: MAR | Karmaşıklık: Orta | Referans: Tobin (1958)

**Matematiksel temel:**

Tobit modeli — sol sansürlü gözlem: $X_{ij}$ yalnızca $X_{ij} > L$ için gözlemleniyor.

Sansürleme altında beklenti (kesilmiş normal):

$$E[X_{ij}|X_{ij}>L] = \mu_j + \sigma_j\cdot\frac{\phi\!\left(\frac{L-\mu_j}{\sigma_j}\right)}{1-\Phi\!\left(\frac{L-\mu_j}{\sigma_j}\right)} = \mu_j + \sigma_j\cdot\lambda(\alpha)$$

$\alpha = (L-\mu_j)/\sigma_j$, $\lambda(\alpha) = \phi(\alpha)/(1-\Phi(\alpha))$ ters Mills oranı.

**Üç sansür tipi:**

| `censor_type` | $a$ | $b$ |
|---|---|---|
| `left` | $(L-\mu)/\sigma$ | $+\infty$ |
| `right` | $-\infty$ | $(L-\mu)/\sigma$ |
| `both` | $(L-\mu)/\sigma$ | $-(L-\mu)/\sigma$ |

Atama: $\hat{X}_{ij} = E[\mathcal{N}_{[a,b]}(\mu_j, \sigma_j^2)]$, `scipy.stats.truncnorm.mean()` ile hesaplanır.

**Parametreler:** `censor_type` (varsayılan `"left"`), `censor_limit` $=L$ (varsayılan 0.0)

---

**M46 — Little MCAR Testi** *(Tanısal)* (`m46_mcar_test.py`)  
Varsayım: MCAR | Karmaşıklık: Düşük | Referans: Little (1988)

**Matematiksel temel:**

$J$ farklı eksiklik deseni. Desen $j$'de $\mathcal{O}_j$ gözlemlenen değişkenler kümesi, $n_j$ gözlem sayısı.

Test istatistiği (Little 1988):

$$d^2 = \sum_{j=1}^{J} n_j \left(\bar{y}_j - \hat{\mu}_{\mathcal{O}_j}\right)^T \hat{\Sigma}_{\mathcal{O}_j\mathcal{O}_j}^{-1} \left(\bar{y}_j - \hat{\mu}_{\mathcal{O}_j}\right)$$

$\hat{\mu}$ ve $\hat{\Sigma}$: available-case tahminleri.

**H₀ altında dağılım:**

$$d^2 \overset{H_0}{\sim} \chi^2\!\left(\sum_j (k_j - 1)\right), \quad k_j = |\mathcal{O}_j|$$

**Karar:**

- $p \geq 0.05$ → MCAR reddedilemez
- $p < 0.05$ → MAR veya MNAR

Atama (pano gösterimi): ortalama atama uygulanır.

---

**M47 — MAR Analizi** *(Tanısal)* (`m47_mar_analysis.py`)  
Varsayım: MAR | Karmaşıklık: Düşük | Referans: Sterne et al. (2009)

**Matematiksel temel:**

Her $j$ için eksiklik göstergesi:

$$R_{ij} = \mathbf{1}[X_{ij} = \text{NA}]$$

Lojistik regresyon modeli:

$$\log\frac{P(R_{ij}=1|\mathbf{x}_{i,-j})}{P(R_{ij}=0|\mathbf{x}_{i,-j})} = \alpha_j + \boldsymbol{\beta}_j^T \mathbf{x}_{i,-j}$$

Anlamlı $\beta_{jk}$: değişken $k$'nın değeri sütun $j$'nin eksikliğini açıklıyor → **MAR kanıtı**.

Tüm $\beta_{jk} \approx 0$: eksiklik hiçbir değişkenle ilişkili değil → **MCAR uyumlu**.

$\beta_{jj} \neq 0$ (sütunun kendi değeriyle ilişki, ölçülemeyen): MNAR şüphesi.

Metadata: her sütun için katsayı sözlüğü, eksik sayı ve yüzdesi.

---

**M48 — MNAR Tanı Analizi** (`m48_mnar_analysis.py`)  
Varsayım: MNAR | Karmaşıklık: Yüksek | Referans: Molenberghs et al. (1998)

**Matematiksel temel:**

Pattern Mixture MNAR ile logistik tanı birleşimi.

**Delta kaymalı atama** (M34 temelli):

$$\hat{X}_{ij}^{MNAR} = \bar{X}_{j,obs} + \delta\,\hat{\sigma}_{j,obs}$$

**Lojistik tanı** — eksikliğin diğer değişkenlerle log-odds ilişkisi:

$$\text{log-odds}(R_{ij}=1|\mathbf{x}_{i,-j}) = \hat{\alpha}_j + \hat{\boldsymbol{\beta}}_j^T\mathbf{x}_{i,-j}$$

Rapor: her sütun için `mar_mean` ($\delta=0$ ataması), `mnar_shifted_mean` ($\delta$ ataması), katsayı sözlüğü.

**Parametre:** `delta` $=\delta$ (varsayılan 0.5, aralık −3.0–+3.0)

---

**M49 — Gizli Değişken / Faktör Analizi** (`m49_latent_variable.py`)  
Varsayım: MAR | Karmaşıklık: Yüksek | Referans: Rubin & Thayer (1982)

**Matematiksel temel:**

Faktör analizi modeli:

$$X_i = \mu + \Lambda F_i + \varepsilon_i, \quad F_i \sim \mathcal{N}(0, I_k), \quad \varepsilon_i \sim \mathcal{N}(0, \Psi)$$

$\Lambda$: $p \times k$ faktör yüklemeleri; $\Psi = \text{diag}(\psi_1,\ldots,\psi_p)$ özgün varyanslar.

**E-Adımı** — faktör skorlarının beklentisi:

$$E[F_i|X_i^{obs}] = (\Lambda^T\Sigma^{-1}\Lambda + I)^{-1}\Lambda^T\Sigma^{-1}(X_i^{cent})^{obs}$$

$\Sigma = \Lambda\Lambda^T + \Psi$ (toplam kovaryans).

**Atama adımı:**

$$\hat{X}_{ij} = \mu_j + \hat{F}_i^T\boldsymbol{\lambda}_j \quad \forall\, i \notin \mathcal{O}_j$$

Gözlemlenen değerler değiştirilmez.

**M-Adımı:**

$$\hat{\Lambda}^{(t+1)} = \left[\sum_i E[X_i F_i^T]\right]\left[\sum_i E[F_iF_i^T]\right]^{-1}$$

$$\hat{\Psi}^{(t+1)} = \text{diag}\left(\hat{S} - \hat{\Lambda}^{(t+1)}\left[\sum_i E[F_iF_i^T]\right]\hat{\Lambda}^{(t+1)T}/n\right)$$

**Varimax döndürme** (`rotation="varimax"`): faktör yükleri rotasyon matrisi $T$ ile döndürülür:

$$\Lambda_{rot} = \Lambda T, \quad T^TT = I$$

$T$ seçimi: $\sum_j \text{Var}(\lambda_{j\cdot}^2)$ maksimize edilir — her faktörün birkaç değişkende yoğunlaşması sağlanır.

**Parametreler:** `n_factors` $=k$ (varsayılan 2), `max_iter` (varsayılan 100), `rotation` (`"none"` veya `"varimax"`)


## 11. GÖRSELLEŞTİRME SİSTEMİ

Tüm grafikler Python tarafında **Plotly** ile oluşturulur ve JSON olarak frontend'e gönderilir. Frontend'deki `PlotlyChart.jsx` bileşeni bu JSON'u çizer. Bu yaklaşım, karmaşık hesaplama mantığını backend'de tutmayı sağlar.

| Grafik | Açıklama |
|--------|----------|
| Missing Bar | Her sütundaki eksik hücre sayısı — çubuk grafik |
| Missing Matrix | Satır bazında eksiklik deseni — siyah/beyaz binary ısı haritası |
| Missing Heatmap | Sütunlar arası eksiklik korelasyonu — Pearson korelasyon ısı haritası |
| Data Correlation | Sayısal sütunlar arası Pearson korelasyon matrisi |
| Distributions | Orijinal vs. sonuç dağılım karşılaştırması (her eksik sütun için) |
| Result Correlation | Orijinal vs. sonuç korelasyon matrisi değişimi |

---

## 12. ÖN İŞLEME İŞLEMLERİ

`POST /api/session/{sid}/preprocess` endpointi, her çağrıda bir veya daha fazla adım (step) dizisi alır ve bunları sırayla uygular. Her adım şu yapıya sahiptir:

```json
{ "op": "scale_standard", "col": "age", "params": {} }
```

---

### 12.1 Sütun İşlemleri

| Kod | Parametreler | Açıklama |
|-----|-------------|----------|
| `drop_col` | — | Sütunu kalıcı olarak sil |
| `rename_col` | `new_name` | Sütun adını değiştir |
| `cast_numeric` | — | Sütunu sayısala çevir; başarısız hücreler → NaN |
| `cast_datetime` | — | Sütunu datetime'a çevir |
| `encode_label` | — | Kategorik → tam sayı (A→0, B→1, ...) |
| `encode_onehot` | — | Her kategori için 0/1 sütunu oluştur |
| `clip_outliers` | — | IQR × 1.5 sınırında aykırı değerleri kırp |
| `scale_standard` | — | Z-score: $(x - \mu) / \sigma$ |
| `scale_minmax` | — | 0–1 normalize: $(x - \min) / (\max - \min)$ |

---

### 12.2 Satır Yönetimi

| Kod | Parametreler | Açıklama |
|-----|-------------|----------|
| `drop_duplicates` | — | Birebir aynı satırları sil |
| `drop_all_nan_rows` | — | Tüm hücreleri NaN olan satırları sil |
| `drop_rows_by_index` | `indices: [0, 3, 7]` | Belirtilen indekslerdeki satırları sil (0 tabanlı); sonrasında indeks sıfırlanır |
| `drop_rows_missing_pct` | `threshold: 50` | Belirtilen yüzdenin üzerinde eksik içeren satırları sil |
| `filter_rows` | `col, operator, value` | Koşulu sağlayan satırları tutar, diğerlerini siler |

`filter_rows` desteklenen operatörler:

| Operatör | Anlam |
|----------|-------|
| `>`, `>=`, `<`, `<=` | Sayısal karşılaştırma |
| `==`, `!=` | Eşitlik (sayısal ve metin) |
| `contains` | Metin içerir (büyük/küçük harf duyarsız) |
| `is_nan` | NaN olanlar (value gerektirmez) |
| `not_nan` | NaN olmayanlar (value gerektirmez) |

---

### 12.3 NLP Metin İşlemleri

Metin içeren sütunları (kategorik, yüksek benzersizlik oranına sahip) sayısal temsile dönüştürür. Bu sayede eksik veri yöntemleri metin sütunlarına dolaylı olarak uygulanabilir.

#### Otomatik Metin Tespiti

`PrepView.jsx` içindeki `ColCard` bileşeni şu heuristic ile bir sütunun potansiyel metin sütunu olduğunu tespit eder:

```javascript
const isTextLike = col.type === 'categorical' &&
    col.unique > 5 &&
    totalRows > 0 &&
    (col.unique / totalRows) > 0.2
```

Koşullar:
1. Sütun tipi kategorik (string dtype)
2. Benzersiz değer sayısı 5'ten fazla (kısa kategorik listeler değil)
3. Benzersizlik oranı > %20 (yüksek kardinalite = muhtemelen serbest metin)

Bu koşullar sağlandığında buton **"★ NLP ▾"** (vurgulu, accent rengi) olarak gösterilir. Diğer kategorik sütunlarda sade "NLP ▾" butonu görünür.

#### TF-IDF (Term Frequency–Inverse Document Frequency)

```
Kod: nlp_tfidf
Parametreler: { max_features: 20 }
```

**Matematiksel çalışma mantığı:**

Her belge (satır) için her terimin ağırlığı hesaplanır:

$$\text{TF-IDF}(t, d) = \underbrace{\frac{f_{t,d}}{\sum_{t'} f_{t',d}}}_{\text{TF: yerel frekans}} \times \underbrace{\log\frac{N}{|\{d : t \in d\}|}}_{\text{IDF: global seyreklik}}$$

- $f_{t,d}$: $t$ teriminin $d$ belgesindeki frekansı
- $N$: toplam belge (satır) sayısı
- $|\{d : t \in d\}|$: $t$ terimini içeren belge sayısı

**Sonuç:** `col_tfidf_kelime1`, `col_tfidf_kelime2`, ... şeklinde `max_features` kadar yeni sayısal sütun eklenir. Orijinal sütun korunur.

**BoW'dan farkı:** IDF terimi yaygın kelimeleri (ve, bir, the) bastırır. "harika" gibi nadir ama önemli kelimeler yüksek ağırlık alır.

#### Bag of Words (BoW)

```
Kod: nlp_bow
Parametreler: { max_features: 20 }
```

Ham kelime frekansı — IDF ağırlıklandırması yapılmaz:

$$\text{BoW}(t, d) = f_{t,d}$$

Sonuç: `col_bow_kelime1`, `col_bow_kelime2`, ... sütunları eklenir.

**TF-IDF ile karşılaştırma:**

| Özellik | BoW | TF-IDF |
|---------|-----|--------|
| Yaygın kelimeler | Yüksek değer | Bastırılır |
| Nadir ama önemli kelimeler | Düşük değer | Vurgulanır |
| Yorumlama | Basit | Daha bilgilendirici |
| Hesaplama | Daha hızlı | Biraz daha yavaş |

#### Duygu Skoru (Sentiment)

```
Kod: nlp_sentiment
Parametreler: {}
```

Her satır için 0–1 arasında tek bir duygu skoru hesaplanır:

```
0.0 → Negatif    0.5 → Nötr    1.0 → Pozitif
```

**Çalışma sırası:**

1. **TextBlob** (kuruluysa): `polarity ∈ [-1, 1]` → $(polarity + 1) / 2$
2. **Keyword fallback** (TextBlob yoksa): Pozitif/negatif anahtar kelime sözlükleriyle:

```python
skor = pos_count / (pos_count + neg_count)   # toplam 0 ise → 0.5
```

Sonuç: `col_sentiment` sütunu eklenir.

#### Gemini Duygu Skoru (AI)

```
Kod: nlp_gemini_sentiment
Parametreler: {}
Gereksinim: .env dosyasında GEMINI_API_KEY
```

Google Gemini 1.5 Flash modeli kullanarak bağlam anlayan duygu analizi yapar. Keyword/TextBlob yöntemlerinin yapamadığı olumsuzlama (`"hiç de iyi değil"` → negatif) ve bağlamsal ifadeleri doğru değerlendirir.

**Çalışma akışı:**

```
1. Boş/NaN metinlere otomatik 0.5 atanır
2. Kalan metinler 500'erli chunk'lara bölünür
3. Her chunk için Gemini'ye tek bir batch istek atılır:

   Prompt:
   "Aşağıdaki metinlerin her birinin duygusunu 0.0–1.0 arası
    sayıyla değerlendir. Sadece JSON array döndür: [0.85, 0.12, ...]"

4. Dönen JSON array parse edilir
5. Tüm chunk'lar birleştirilerek col_sentiment sütunu oluşturulur
```

**Hata yönetimi:**
- API key yoksa veya geçersizse: açık hata mesajı, uygulama durmaz
- Gemini bozuk JSON döndürürse: `re.search(r'\[[\d\s.,]+\]')` ile en iyi eşleşme bulunur, yine de başarısız olursa `HTTPException(400)` fırlatılır
- Rate limit: Free tier'da batch gönderim (sütun başına 1-2 istek) limiti aşmaz

**API Key kurulumu:**

```bash
# Proje kök dizininde .env dosyası oluşturun:
GEMINI_API_KEY=AIza...keyiniz...
```

Key, [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) adresinden ücretsiz alınabilir (Free tier: günlük 1.500 istek).

**Keyword vs TextBlob vs Gemini karşılaştırması:**

| Metin | Keyword | TextBlob | Gemini |
|---|---|---|---|
| "harika ürün" | 1.0 ✓ | 0.85 ✓ | 0.92 ✓ |
| "hiç de iyi değil" | 0.8 ✗ | 0.6 ✗ | 0.08 ✓ |
| "fena değil" | 0.0 ✗ | 0.35 ~ | 0.65 ✓ |
| "ortalama bir deneyimdi" | 0.5 ~ | 0.5 ~ | 0.48 ✓ |

Sonuç: `col_sentiment` sütunu eklenir (orijinal metin sütunu korunur).

#### Neden NLP Preprocessing'de?

Eksik veri yöntemlerinin büyük çoğunluğu (EM, MICE, Multiple Imputation) yalnızca sayısal matrisler üzerinde çalışır. Bir metin sütunundaki NaN'ı doldurmak için o sütunun sayısal bir temsili gerekir.

```
"yorum" sütunu (string, NaN'lar var)
          ↓  nlp_tfidf
yorum_tfidf_iyi (float), yorum_tfidf_harika (float), ...
          ↓  MICE / EM
Eksik değerler diğer sayısal sütunlarla birlikte doldurulur
```

---

### 12.4 Otomatik Dtype Yeniden Çıkarımı

**Problem:** Excel'de ilk satır açıklama metni içerdiğinde pandas tüm sütunu `object` dtype'a çeker. O satır silindikten sonra bile pandas dtype'ı otomatik güncellemez.

**Çözüm:** Her preprocessing pipeline çalışmasının sonunda, `sessions.update` çağrısından önce şu kontrol uygulanır:

```python
for col in df.columns:
    if df[col].dtype == object:
        converted = pd.to_numeric(df[col], errors="coerce")
        original_non_null = df[col].notna().sum()
        converted_non_null = converted.notna().sum()
        # Yalnızca TÜM mevcut değerler sayısala dönüşebildiyse uygula
        if original_non_null > 0 and converted_non_null == original_non_null:
            df[col] = converted
```

**Güvenlik koşulu:** `converted_non_null == original_non_null` — eğer dönüşüm herhangi bir mevcut değeri NaN'a çeviriyorsa (gerçek metin var demektir) sütun **dokunulmadan bırakılır**.

**Tipik senaryo:**
1. Excel yüklendi → 1. satırda `"Exchange rate KRW/EUR"` metni var
2. Sütun `object` dtype — "KATEGORİK" gösterilir
3. Kullanıcı satır 0'ı siler (`drop_rows_by_index: [0]`)
4. Otomatik kontrol çalışır → tüm kalan değerler sayısal
5. Sütun `float64`'e çevrilir → "SAYISAL" gösterilir

---

### 12.5 İşlem Günlüğü

Her preprocessing adımı kalıcı olarak loglanır. Log kaydının yapısı:

```javascript
{
    no:   3,           // Adım numarası (oturum genelinde sıralı)
    msg:  "3 satır silindi (eksiklik > %50)",  // Backend mesajı
    time: "18:24:07"   // Yerel saat (HH:MM:SS)
}
```

Log kronolojik sırayla tutulur (en eski üstte, en yeni altta). İşlem günlüğü aşağıdaki indirme seçeneklerini sunar:

- **⬇ CSV İndir** → İşlenmiş verinin CSV hali
- **⬇ Excel İndir** → İşlenmiş verinin Excel hali

> **Not:** Bu indirmeler preprocessing sonrası veridir, yöntem uygulaması sonrası sarı hücreli Excel değildir. Sarı hücreli Excel "Dışa Aktar" sekmesindedir.

---

## 13. DIŞA AKTARMA SİSTEMİ

### `utils/export.py`

**CSV Export:** `pandas.to_csv(index=False)` — Her boyutta saniyeler içinde çalışır.

**Excel Export (openpyxl):**

openpyxl kütüphanesi ile hücre hücre yazılır. Sarı vurgulama mantığı:

```python
was_missing = original.isnull()  # Orijinalde hangi hücreler boştu?

for her hücre:
    if was_missing[satır][sütun] == True   # Orijinalde boştu
    AND pd.notna(value):                    # VE algoritma doldurdu
        cell.fill = sarı_renk              # → SARI
```

`pd.notna(value)` koşulu sayesinde yalnızca **gerçekten doldurulmuş** hücreler sarı olur. Algoritmanın dolduramadığı (boş kalan) hücreler sarı olmaz.

**Büyük veride XLSX sorunu:** openpyxl Python döngüsü ile hücre hücre yazar. 271K × 15 = 4 milyon hücre için bu 10+ dakika alabilir.

**TXT Rapor:** Yöntem adı, parametreler, eksiklik özeti, sütun bazlı istatistikler. Anında oluşturulur.

---

## 14. PERFORMANS NOTLARI

| İşlem | 150 satır | 10K satır | 271K satır |
|-------|-----------|-----------|------------|
| CSV Yükleme | < 1s | ~1s | ~3s |
| Profil + Öneri | < 1s | ~3s | ~10s |
| M03 Ortalama Atama | < 1s | < 1s | ~2s |
| M06 Regresyon | ~1s | ~5s | ~30s |
| M09 EM (100 iter.) | ~2s | ~30s | **dakikalar** |
| M22 MICE (M=5) | ~5s | ~60s | **dakikalar** |
| M27 Kalman | ~1s | ~5s | ~20s |
| CSV Export | < 1s | ~1s | ~3s |
| Excel Export | ~2s | ~30s | **10+ dakika** |
| TXT Rapor | < 1s | < 1s | < 1s |

---

## 15. BİLİNEN SINIRLAMALAR

1. **Session kalıcı değil:** Backend yeniden başlarsa tüm veriler ve sonuçlar kaybolur.
2. **XLSX büyük veride çok yavaş:** 100K+ satırda sarı hücre vurgulaması çok uzun sürer. Alternatif: büyük veride sade `pandas.to_excel()` kullanmak.
3. **Kategorik atama kısıtlı:** M09 (EM), M22 (MICE), M08 (MI) gibi yöntemler kategorik sütunları işlemez — sadece sayısal sütunlara uygulanır.
4. **Tek kullanıcı optimizasyonu:** `ThreadPoolExecutor(max_workers=4)` — ağır işlemler senkron çalışır, birden fazla kullanıcı varsa bekleyebilirler.
5. **MNAR yöntemleri teorik:** M34, M35, M38 gibi MNAR yöntemleri pratik kullanımda gerçek MNAR parametrelerinin araştırmacı tarafından belirlenmesini gerektirir.
6. **miceforest opsiyonel:** Yüklü değilse M22 sklearn fallback'e geçer.

---

---

## 16. YARDIMCI KATMAN — utils/ DOSYALARI

`utils/` klasörü, backend'in iş mantığını taşıyan 7 Python modülünden oluşur. Her modül tek bir sorumluluk alanına odaklanır ve birbirinden bağımsız içe aktarılabilir.

```
utils/
├── __init__.py          ← Paket tanımlayıcısı
├── data_loader.py       ← Dosya yükleme ve demo veri üretme
├── missing_viz.py       ← Eksiklik görselleştirme grafikleri
├── comparison.py        ← Orijinal/sonuç karşılaştırma görünümleri
├── diagnostics.py       ← Little MCAR testi
├── statistics.py        ← İstatistiksel özet ve metrik kartlar
├── export.py            ← CSV / Excel / TXT dışa aktarma
└── recommender.py       ← Otomatik yöntem öneri motoru (bkz. Bölüm 9)
```

---

### 16.1 `__init__.py` — Paket Tanımlayıcısı

Boş bir dosyadır; `utils/` klasörünü Python paketi olarak tanımlar. Herhangi bir içe aktarma kodu içermez.

---

### 16.2 `data_loader.py` — Veri Yükleme ve Demo Veri

**Sorumluluk:** Kullanıcı dosyası yükleme ve hazır demo veri setleri.

#### Fonksiyonlar

**`load_uploaded_file(uploaded_file) → pd.DataFrame | None`**

Streamlit `UploadedFile` nesnesini pandas DataFrame'e çevirir.

```python
# Desteklenen formatlar:
.csv   → pd.read_csv(uploaded_file)
.xlsx  → pd.read_excel(uploaded_file)
.xls   → pd.read_excel(uploaded_file)
```

Desteklenmeyen uzantılarda `st.error()` ile hata gösterir ve `None` döner.

**`load_demo_data(name: str) → pd.DataFrame`**

İki hazır demo veri seti üretir:

| `name` parametresi | Veri Seti | Eksiklik Türü | Eksiklik Oranı |
|---|---|---|---|
| `"iris"` / `"iris_missing"` | sklearn Iris (150 satır, 4 sayısal + 1 kategorik) | MCAR | ~%20 (rastgele) |
| `"housing"` / `"boston_missing"` | California Housing (500 satır, 8 sayısal) | MAR | ~%15 (hedef değere bağlı) |

Iris demosunda tüm sayısal sütunlara bağımsız rastgele maske uygulanır (`np.random.random < 0.20`).

Housing demosunda eksiklik hedefe bağımlıdır: `MedHouseVal < 0.30. yüzdelik` diliminde kalan satırlar %15 olasılıkla eksik bırakılır — bu MAR örüntüsü oluşturur.

**`get_missing_summary(df) → pd.DataFrame`**

Yalnızca eksik değer içeren sütunları özetler:

```
Sütun | Eksik Sayı | Eksik % | Veri Tipi
```

---

### 16.3 `missing_viz.py` — Eksiklik Görselleştirme Grafikleri

**Sorumluluk:** Veri sekmesindeki 4 Plotly grafiğini üretir. Streamlit bağımlılığı yoktur; `go.Figure` nesnesi döner.

#### Fonksiyonlar

**`render_missing_bar(df) → go.Figure`**

Her sütundaki eksiklik oranını kırmızı çubuk grafik olarak gösterir. Sütunlar eksiklik oranına göre azalan sırada sıralanır. Eksik değer olmayan sütunlar grafiğe dahil edilmez.

```
Çıktı: Sütun adları (x) × Eksiklik % (y) — kırmızı (#e74c3c)
```

**`render_missing_matrix(df) → go.Figure`**

Satır × sütun ikili ısı haritası: her hücre ya **yeşil** (mevcut) ya **kırmızı** (eksik).

- Büyük veri setlerinde performans için en fazla **500 satır** örneklenir (`random_state=42`).
- Eksiklik desenlerini görsel olarak tanımlamak için kullanılır.

```python
matrix = sample.isnull().astype(int)   # 0=mevcut, 1=eksik
colorscale = [[0, "#2ecc71"], [1, "#e74c3c"]]
```

**`render_missing_heatmap(df) → go.Figure`**

Eksiklik göstergeleri arasındaki Pearson korelasyon ısı haritası.

- Her sütun için `0/1` eksiklik göstergesi oluşturulur.
- Bu göstergeler arasındaki korelasyon hesaplanır.
- Yüksek korelasyon → iki sütunun aynı satırlarda birlikte eksik olduğunu gösterir (monoton / yapısal eksiklik).
- En az 2 eksik sütun gereklidir.

**`render_data_correlation(df) → go.Figure`**

Sayısal sütunlar arası Pearson korelasyon matrisi. Literatür standardı renk paleti (`#d73027` → beyaz → `#4575b4`) kullanılır. Hücre üzerinde `r = 0.xxx` değeri yazdırılır. Grafik yüksekliği değişken sayısıyla dinamik olarak ölçeklenir:

```python
height = max(520, min(1000, 60 * n + 120))
```

---

### 16.4 `comparison.py` — Orijinal / Sonuç Karşılaştırma

**Sorumluluk:** Yöntem uygulandıktan sonra Sonuçlar sekmesindeki üç karşılaştırma görünümünü çizer. Streamlit ve Plotly birlikte kullanılır.

#### Fonksiyonlar

**`render_comparison(original, result) → None`**

İki sütunlu yan yana tablo görünümü (ilk 50 satır):

| Sol sütun | Sağ sütun |
|---|---|
| Orijinal veri — eksik hücreler **kırmızı** arka plan | Doldurulmuş veri — atanan hücreler **mavi** arka plan |

Renklendirme mantığı:
```python
_highlight_missing(val)   # NaN ise → kırmızı (#ffcccc)
_highlight_imputed(orig, imp)  # orijinal NaN idi VE artık dolu → mavi (#cce5ff)
```

**`render_distribution_comparison(original, result, num_cols) → None`**

Her sayısal sütun için yan yana iki grafik üretir (en fazla 8 sütun):

- **Sol:** Üst üste bindirilen histogram — orijinal (kırmızı, %55 saydamlık) + doldurulmuş (mavi, %55 saydamlık)
- **Sağ:** Kutu grafiği (box plot) — orijinal vs. doldurulmuş

Bu grafik, atama yönteminin dağılıma etkisini doğrudan görselleştirir.

**`render_correlation_comparison(original, result, num_cols) → None`**

Üç yan yana korelasyon ısı haritası:

```
[Orijinal Korelasyon] | [Doldurulmuş Korelasyon] | [Delta = Fark]
```

Delta matrisi `corr_sonuç - corr_orijinal` olarak hesaplanır. Pozitif delta → atama iki değişken arasındaki korelasyonu artırdı; negatif → azalttı.

---

### 16.5 `diagnostics.py` — İstatistiksel Tanı

**Sorumluluk:** Little (1988) MCAR testi. Recommender motorunun MCAR/MAR kararı bu modüle dayanır.

#### Fonksiyonlar

**`little_mcar_test(df) → Dict`**

Test adımları:

1. Yalnızca sayısal sütunlar seçilir (en az 2 gerekli).
2. Tüm veri üzerinden genel ortalama vektörü $\hat{\mu}$ ve kovaryans matrisi $\hat{\Sigma}$ hesaplanır.
3. Farklı eksiklik desenleri ($j$) belirlenir: her satırın hangi sütunlarının eksik olduğu tuple olarak etiketlenir.
4. Her desen için:

$$\chi^2 \mathrel{+}= n_j \cdot (\bar{y}_j - \hat{\mu}_j)^T \hat{\Sigma}_j^{-1} (\bar{y}_j - \hat{\mu}_j)$$

   Kovaryans tersi `np.linalg.pinv` (pseudo-inverse) ile hesaplanır — tekil matris sorunlarına karşı.

5. Serbestlik derecesi: $df = \sum_j (k_j - 1)$ ($k_j$ = desendeki gözlemlenen değişken sayısı).
6. p-değeri: `1 - scipy.stats.chi2.cdf(chi2_stat, dof)`

**Dönen sözlük:**

```python
{
    "chi2":           float,   # test istatistiği
    "df":             int,     # serbestlik derecesi
    "p_value":        float,   # p-değeri
    "interpretation": str,     # insan okunabilir yorum
}
```

**Hata durumları:**
- Sayısal sütun < 2 → tüm değerler `None`
- Serbestlik derecesi ≤ 0 → tüm değerler `None`
- Tek bir desen için matris tersi alınamazsa o desen atlanır, hesaplama devam eder

---

### 16.6 `statistics.py` — İstatistiksel Özet

**Sorumluluk:** Sonuçlar sekmesindeki sayısal karşılaştırma tablosunu ve 4 özet metrik kartını üretir.

#### Fonksiyonlar

**`compute_stats_summary(original, result, num_cols) → pd.DataFrame`**

Her sayısal sütun için orijinal ve doldurulmuş dağılımı karşılaştırır:

| Sütun | Orijinal Ort. | Doldurulmuş Ort. | Orijinal Std | Doldurulmuş Std | KS-test p | t-test p |
|---|---|---|---|---|---|---|

- **KS testi** (`scipy.stats.ks_2samp`): İki dağılımın aynı dağılımdan gelmediğini test eder. p < 0.05 → atama dağılımı değiştirdi.
- **Welch t-testi** (`stats.ttest_ind(equal_var=False)`): Ortalamalar anlamlı farklı mı? p < 0.05 → ortalama kayması var.

En az 2 gözlem içermeyen sütunlar hesaplamadan çıkarılır.

**`compute_metric_cards(original, result, num_cols) → dict`**

Sonuçlar sekmesinin üst kısmındaki 4 başlık metriğini hesaplar:

| Metrik | Hesaplama |
|---|---|
| `original_missing` | Orijinal toplam eksik hücre sayısı |
| `imputed_count` | Doldurulan hücre sayısı (`orijinal_eksik - sonuç_eksik`) |
| `mean_change_pct` | Sütunlar arası ortalama değişim % (mutlak, ağırlıksız ortalama) |
| `var_ratio_pct` | `sonuç_varyans / orijinal_varyans × 100` — varyans korunumu |

`mean_change_pct` formülü:
```python
abs((res_means - orig_means) / orig_means).mean() × 100
```
`var_ratio_pct` formülü:
```python
(res_var / orig_var).mean() × 100
# 100 = varyans değişmedi; <100 = varyans küçüldü (ortalama atama etkisi)
```

---

### 16.7 `export.py` — Dışa Aktarma

**Sorumluluk:** Üç farklı format için indirilebilir dosya içeriği üretir. Tüm fonksiyonlar `bytes` döner.

#### Fonksiyonlar

**`get_csv_download(df) → bytes`**

```python
df.to_csv(index=False).encode("utf-8")
```

İndeks sütunu eklenmez. UTF-8 kodlaması Türkçe karakter desteği sağlar. Her boyutta saniyeler içinde çalışır.

**`get_excel_download(original, result) → bytes`**

openpyxl ile sarı hücreli Excel dosyası üretir:

```
Hücre sarı olma koşulu:
  1. Orijinal veride bu hücre NaN idi  (was_missing)
  2. Sonuç verisinde bu hücre dolu     (pd.notna(value))
  3. Değer boş string değil            (str(value).strip() != "")
```

Sarı renk: `PatternFill(start_color="FFFF00", fill_type="solid")`

Başlık satırı kalın (`Font(bold=True)`) olarak biçimlendirilir.

openpyxl yüklü değilse otomatik olarak `get_csv_download(result)` döner (fallback).

> **Performans uyarısı:** openpyxl Python döngüsüyle hücre hücre yazar. 100K+ satırda bu 10+ dakika sürebilir (bkz. Bölüm 14).

**`get_report_download(original, result, result_info) → bytes`**

UTF-8 düz metin raporu üretir. İçerik:

```
══════════════════════════════════════
        EKSİK VERİ ANALİZİ RAPORU
══════════════════════════════════════
Rapor tarihi     : 2026-06-05 14:32:11
Kullanılan metod : 09 — EM Algoritması

─── VERİ BİLGİSİ ────────────────────
Orijinal boyut   : 271116 satır × 15 sütun
Orijinal eksik   : 24301
Doldurulmuş      : 18750
Kalan eksik      : 5551

─── PARAMETRELER ────────────────────
  max_iter: 100
  tol: 0.001

─── HESAPLAMA META-VERİSİ ───────────
  iterations: 47
  converged: True

─── İSTATİSTİKSEL ÖZET ─────────────
  sütun_adı   mean: orijinal → doldurulmuş   std: orijinal → doldurulmuş
══════════════════════════════════════
```

`result_info` sözlüğünden `method_id`, `method_name`, `params`, `metadata` alanları okunur.

---

### 16.8 `recommender.py` — Otomatik Öneri Motoru

Bu modülün tam açıklaması **Bölüm 9**'da verilmiştir. Özet:

| Fonksiyon | Görevi |
|---|---|
| `profile_data(df)` | 11 veri özelliği çıkarır (eksiklik oranı, aykırı değer, zaman serisi, vb.) |
| `_run_mcar(df)` | `diagnostics.little_mcar_test()` çağırır, hata olursa `None` döner |
| `recommend_methods(df)` | Profil + MCAR sonucuna göre 11 kural çalıştırır, öncelikli öneri listesi döner |
| `build_recommendation_table(recs, registry)` | Öneri listesini Streamlit tablosu için DataFrame'e çevirir |

---

*Belge sonu — Eksik Veri Analizi Dashboard v2.0*
