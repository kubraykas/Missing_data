"""FastAPI backend — Eksik Veri Analizi Dashboard."""
import sys
import os
import io
import json
import asyncio
import traceback
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Optional

# ── .env yükle ──────────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    _env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '.env')
    load_dotenv(_env_path)
except ImportError:
    pass

_executor = ThreadPoolExecutor(max_workers=4)

import numpy as np
import pandas as pd
import plotly.io as pio
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

# ── path bootstrap ──────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from assets.method_descriptions import MATH_DETAILS, METHOD_DESCRIPTIONS, PARAM_DESCRIPTIONS
from methods import METHODS_REGISTRY
from utils.data_loader import get_missing_summary, load_demo_data
from utils.export import get_csv_download, get_excel_download, get_report_download
from utils.missing_viz import render_missing_bar, render_missing_heatmap, render_missing_matrix, render_data_correlation
from utils.recommender import build_recommendation_table, recommend_methods
import backend.sessions as sessions

# ── app ──────────────────────────────────────────────────────────────────────
app = FastAPI(title="Eksik Veri Analizi API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── helpers ──────────────────────────────────────────────────────────────────

def _df_to_json(df: pd.DataFrame) -> Dict:
    """Serialize DataFrame to JSON-safe dict (NaN → null)."""
    cols = df.columns.tolist()
    rows = json.loads(df.to_json(orient="values"))
    dtypes = {c: str(df[c].dtype) for c in cols}
    return {"columns": cols, "rows": rows, "dtypes": dtypes}


def _fig_to_json(fig) -> str:
    return pio.to_json(fig)


def _data_info(df: pd.DataFrame) -> Dict:
    total = df.shape[0] * df.shape[1]
    missing = int(df.isna().sum().sum())
    return {
        "rows": df.shape[0],
        "cols": df.shape[1],
        "missing_count": missing,
        "missing_pct": round(missing / total * 100, 2) if total else 0,
    }


def _param_schema(module, mid: str = "") -> list:
    schema = []
    param_descs = PARAM_DESCRIPTIONS.get(mid, {})
    for key, default in module.DEFAULT_PARAMS.items():
        entry = {}
        if isinstance(default, bool):
            entry = {"key": key, "type": "boolean", "default": default}
        elif isinstance(default, float):
            entry = {"key": key, "type": "float", "default": default}
        elif isinstance(default, int):
            entry = {"key": key, "type": "integer", "default": default}
        else:
            entry = {"key": key, "type": "string", "default": str(default)}
        # Parametre açıklamaları
        pd_entry = param_descs.get(key, {})
        if pd_entry:
            entry["label"] = pd_entry.get("label", key)
            entry["description"] = pd_entry.get("description", "")
            entry["detail"] = pd_entry.get("detail", "")
        schema.append(entry)
    return schema


# ── session ──────────────────────────────────────────────────────────────────

@app.post("/api/session")
def create_session():
    sid = sessions.new_session()
    return {"session_id": sid}


@app.get("/api/session/{sid}")
def check_session(sid: str):
    """Session'ın hâlâ var olup olmadığını kontrol et."""
    if sessions.get(sid) is None:
        raise HTTPException(404, "Session not found")
    return {"ok": True}


# ── data loading ─────────────────────────────────────────────────────────────

@app.post("/api/session/{sid}/upload")
async def upload_file(sid: str, file: UploadFile = File(...)):
    sess = sessions.get(sid)
    if sess is None:
        raise HTTPException(404, "Session not found")
    content = await file.read()
    name = file.filename or ""
    try:
        if name.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        elif name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(content))
        else:
            # try CSV fallback
            df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(400, f"Dosya okunamadi: {e}")
    sessions.update(sid, df=df, result_df=None, result_metadata=None, result_info=None)
    return _data_info(df)


@app.get("/api/session/{sid}/demo/{name}")
def load_demo(sid: str, name: str):
    sess = sessions.get(sid)
    if sess is None:
        raise HTTPException(404, "Session not found")
    try:
        df = load_demo_data(name)
    except Exception as e:
        raise HTTPException(400, str(e))
    sessions.update(sid, df=df, result_df=None, result_metadata=None, result_info=None)
    return _data_info(df)


# ── data preview ─────────────────────────────────────────────────────────────

@app.get("/api/session/{sid}/preview")
def get_preview(sid: str, n: int = 50):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    df = sess["df"]
    return _df_to_json(df.head(n))


@app.get("/api/session/{sid}/missing-stats")
def get_missing_stats(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    df = sess["df"]
    summary = get_missing_summary(df)
    return json.loads(summary.to_json(orient="split"))


@app.get("/api/session/{sid}/charts/missing-bar")
def chart_missing_bar(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    fig = render_missing_bar(sess["df"])
    return {"figure": _fig_to_json(fig)}


@app.get("/api/session/{sid}/charts/missing-matrix")
def chart_missing_matrix(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    fig = render_missing_matrix(sess["df"])
    return {"figure": _fig_to_json(fig)}


@app.get("/api/session/{sid}/charts/missing-heatmap")
def chart_missing_heatmap(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    fig = render_missing_heatmap(sess["df"])
    return {"figure": _fig_to_json(fig)}


@app.get("/api/session/{sid}/charts/data-correlation")
def chart_data_correlation(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    fig = render_data_correlation(sess["df"])
    return {"figure": _fig_to_json(fig)}


# ── preprocessing ─────────────────────────────────────────────────────────────

@app.get("/api/session/{sid}/column-stats")
def get_column_stats(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    df = sess["df"]
    result = []
    for col in df.columns:
        s = df[col]
        missing_count = int(s.isna().sum())
        missing_pct = round(100 * missing_count / len(df), 1) if len(df) > 0 else 0.0
        unique_count = int(s.nunique(dropna=True))
        if pd.api.types.is_numeric_dtype(s):
            col_type = "numeric"
            non_null = s.dropna()
            stats = {
                "min": round(float(non_null.min()), 4) if not non_null.empty else None,
                "max": round(float(non_null.max()), 4) if not non_null.empty else None,
                "mean": round(float(non_null.mean()), 4) if not non_null.empty else None,
            }
            sample = [round(float(v), 4) if pd.notna(v) else None for v in non_null.head(3).tolist()]
        elif pd.api.types.is_datetime64_any_dtype(s):
            col_type = "datetime"
            stats = {}
            sample = [str(v) for v in s.dropna().head(3).tolist()]
        else:
            col_type = "categorical"
            non_null = s.dropna()
            mode_val = str(non_null.mode().iloc[0]) if not non_null.empty else None
            stats = {"top": mode_val}
            sample = [str(v) for v in non_null.head(3).tolist()]
        entry = {
            "name": col,
            "dtype": str(s.dtype),
            "type": col_type,
            "missing_count": missing_count,
            "missing_pct": missing_pct,
            "unique": unique_count,
            "sample": sample,
        }
        entry.update(stats)
        result.append(entry)
    return {"columns": result, "total_rows": len(df)}


class PrepStep(BaseModel):
    op: str
    col: Optional[str] = None
    params: Dict[str, Any] = {}


class PrepRequest(BaseModel):
    steps: list


@app.post("/api/session/{sid}/preprocess")
def preprocess_data(sid: str, body: PrepRequest):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    df = sess["df"].copy(deep=True)
    # Bazı veri kaynaklarından gelen numpy dizileri read-only işaretli olabilir.
    # Etkilenen sütunları açıkça kopyala.
    for _c in list(df.columns):
        arr = df[_c].values
        if isinstance(arr, np.ndarray) and not arr.flags.writeable:
            df[_c] = arr.copy()
    log = []
    for step in body.steps:
        if isinstance(step, dict):
            op = step.get("op", "")
            col = step.get("col")
            params = step.get("params", {}) or {}
        else:
            op = step.op
            col = step.col
            params = step.params or {}
        try:
            if op == "drop_col":
                if col not in df.columns:
                    raise ValueError(f"Sütun bulunamadı: {col}")
                df = df.drop(columns=[col])
                log.append(f"'{col}' sütunu silindi")

            elif op == "rename_col":
                new_name = params.get("new_name", col)
                df = df.rename(columns={col: new_name})
                log.append(f"'{col}' → '{new_name}' olarak yeniden adlandırıldı")

            elif op == "cast_numeric":
                df[col] = pd.to_numeric(df[col], errors="coerce")
                log.append(f"'{col}' sayısala dönüştürüldü")

            elif op == "cast_datetime":
                df[col] = pd.to_datetime(df[col], errors="coerce")
                log.append(f"'{col}' tarih tipine dönüştürüldü")

            elif op == "drop_duplicates":
                before = len(df)
                df = df.drop_duplicates()
                log.append(f"{before - len(df)} tekrar satır silindi")

            elif op == "drop_all_nan_rows":
                before = len(df)
                df = df.dropna(how="all")
                log.append(f"{before - len(df)} tamamen boş satır silindi")

            elif op == "drop_rows_by_index":
                indices = params.get("indices", [])
                if not indices:
                    raise ValueError("Silinecek satır indeksleri belirtilmedi")
                valid = [i for i in indices if i in df.index]
                df = df.drop(index=valid)
                df = df.reset_index(drop=True)
                log.append(f"{len(valid)} satır indekse göre silindi")

            elif op == "drop_rows_missing_pct":
                threshold = float(params.get("threshold", 50))
                before = len(df)
                min_valid = int(np.ceil(len(df.columns) * (1 - threshold / 100)))
                df = df.dropna(thresh=min_valid)
                df = df.reset_index(drop=True)
                log.append(f"{before - len(df)} satır silindi (eksiklik > %{threshold})")

            elif op == "filter_rows":
                fcol   = params.get("col")
                fop    = params.get("operator")
                fval   = params.get("value")
                if fcol not in df.columns:
                    raise ValueError(f"Sütun bulunamadı: {fcol}")
                s = df[fcol]
                # Try numeric comparison first
                try:
                    fval_num = float(fval)
                    use_num = True
                except (TypeError, ValueError):
                    use_num = False
                if fop == "==":
                    mask = (s.astype(str) == str(fval)) if not use_num else (s == fval_num)
                elif fop == "!=":
                    mask = (s.astype(str) != str(fval)) if not use_num else (s != fval_num)
                elif fop == ">":
                    mask = s > fval_num
                elif fop == ">=":
                    mask = s >= fval_num
                elif fop == "<":
                    mask = s < fval_num
                elif fop == "<=":
                    mask = s <= fval_num
                elif fop == "contains":
                    mask = s.astype(str).str.contains(str(fval), na=False)
                elif fop == "is_nan":
                    mask = s.isna()
                elif fop == "not_nan":
                    mask = s.notna()
                else:
                    raise ValueError(f"Bilinmeyen operatör: {fop}")
                before = len(df)
                df = df[mask].reset_index(drop=True)
                log.append(f"Filtre uygulandı ({fcol} {fop} {fval}): {before - len(df)} satır kaldırıldı, {len(df)} satır kaldı")

            elif op == "encode_label":
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                non_null = df[col].dropna()
                encoded_vals = le.fit_transform(non_null.astype(str))
                new_series = pd.Series(np.nan, index=df.index, dtype=float)
                new_series.loc[non_null.index] = encoded_vals.astype(float)
                df[col] = new_series
                log.append(f"'{col}' label encode edildi ({len(le.classes_)} kategori → sayı)")

            elif op == "encode_onehot":
                dummies = pd.get_dummies(df[col], prefix=col, dummy_na=False)
                df = pd.concat([df.drop(columns=[col]), dummies], axis=1)
                log.append(f"'{col}' one-hot encode edildi ({len(dummies.columns)} yeni sütun oluşturuldu)")

            elif op == "clip_outliers":
                q1 = df[col].quantile(0.25)
                q3 = df[col].quantile(0.75)
                iqr = q3 - q1
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr
                clipped = int(((df[col] < lower) | (df[col] > upper)).sum())
                df[col] = df[col].clip(lower, upper)
                log.append(f"'{col}' için {clipped} aykırı değer kırpıldı (IQR ×1.5)")

            elif op == "scale_standard":
                mean = df[col].mean()
                std = df[col].std()
                if std > 0:
                    df[col] = (df[col] - mean) / std
                log.append(f"'{col}' standart ölçeklendi (z-score, μ={mean:.3f}, σ={std:.3f})")

            elif op == "scale_minmax":
                mn = df[col].min()
                mx = df[col].max()
                if mx > mn:
                    df[col] = (df[col] - mn) / (mx - mn)
                log.append(f"'{col}' 0–1 aralığına normalize edildi (min={mn:.3f}, max={mx:.3f})")

            elif op == "nlp_tfidf":
                from sklearn.feature_extraction.text import TfidfVectorizer
                max_features = int(params.get("max_features", 20))
                texts = df[col].fillna('').astype(str)
                vec = TfidfVectorizer(max_features=max_features)
                mat = vec.fit_transform(texts)
                feat_names = [f"{col}_tfidf_{f}" for f in vec.get_feature_names_out()]
                tfidf_df = pd.DataFrame(mat.toarray(), columns=feat_names, index=df.index)
                df = pd.concat([df, tfidf_df], axis=1)
                log.append(f"'{col}' → TF-IDF ({len(feat_names)} özellik sütunu eklendi, max={max_features})")

            elif op == "nlp_bow":
                from sklearn.feature_extraction.text import CountVectorizer
                max_features = int(params.get("max_features", 20))
                texts = df[col].fillna('').astype(str)
                vec = CountVectorizer(max_features=max_features)
                mat = vec.fit_transform(texts)
                feat_names = [f"{col}_bow_{f}" for f in vec.get_feature_names_out()]
                bow_df = pd.DataFrame(mat.toarray(), columns=feat_names, index=df.index)
                df = pd.concat([df, bow_df], axis=1)
                log.append(f"'{col}' → Bag of Words ({len(feat_names)} özellik sütunu eklendi, max={max_features})")

            elif op == "nlp_sentiment":
                score_col = f"{col}_sentiment"
                try:
                    from textblob import TextBlob
                    df[score_col] = df[col].fillna('').astype(str).apply(
                        lambda x: round((TextBlob(x).sentiment.polarity + 1) / 2, 4)
                    )
                    log.append(f"'{col}' → '{score_col}' duygu skoru eklendi (0-1, TextBlob)")
                except ImportError:
                    _pos = {'good','great','excellent','best','love','happy','perfect','nice','wonderful','fantastic',
                            'iyi','güzel','harika','mükemmel','seviyorum','beğendim','süper','muhteşem','başarılı'}
                    _neg = {'bad','terrible','awful','worst','hate','poor','horrible','ugly','disappointing','never',
                            'kötü','berbat','nefret','rezalet','beğenmedim','yetersiz','başarısız','vasat','şikâyet'}
                    def _kw_sentiment(text):
                        tl = str(text).lower()
                        tokens = set(tl.split())
                        pos = len(tokens & _pos)
                        neg = len(tokens & _neg)
                        total = pos + neg
                        return round(pos / total, 4) if total else 0.5
                    df[score_col] = df[col].fillna('').apply(_kw_sentiment)
                    log.append(f"'{col}' → '{score_col}' duygu skoru eklendi (0-1, anahtar kelime tabanlı)")

            elif op == "nlp_gemini_sentiment":
                score_col = f"{col}_sentiment"
                api_key = os.environ.get("GEMINI_API_KEY", "")
                if not api_key or api_key == "YOUR_API_KEY_HERE":
                    raise HTTPException(400, "Gemini API key bulunamadı. Lütfen .env dosyasına GEMINI_API_KEY ekleyin.")
                texts = df[col].fillna("").astype(str).tolist()
                # Boş metinlere 0.5 ver, gerisini Gemini'ye gönder
                scores = [None] * len(texts)
                non_empty_indices = [i for i, t in enumerate(texts) if t.strip()]
                non_empty_texts = [texts[i] for i in non_empty_indices]
                # Chunk'lara böl (500'er)
                CHUNK = 500
                all_chunk_scores = []
                try:
                    import google.generativeai as genai
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    for chunk_start in range(0, len(non_empty_texts), CHUNK):
                        chunk = non_empty_texts[chunk_start:chunk_start + CHUNK]
                        numbered = "\n".join(f"{i+1}. {t}" for i, t in enumerate(chunk))
                        prompt = (
                            "Aşağıdaki metinlerin her birinin duygusunu 0.0 (çok negatif) ile 1.0 (çok pozitif) "
                            "arasında bir ondalık sayıyla değerlendir. "
                            "Yanıt olarak SADECE JSON sayı dizisi döndür, başka hiçbir şey yazma.\n"
                            "Örnek format: [0.85, 0.12, 0.50]\n\n"
                            f"{numbered}"
                        )
                        response = model.generate_content(prompt)
                        raw = response.text.strip()
                        # JSON array'i parse et
                        match = re.search(r'\[[\d\s.,]+\]', raw)
                        if not match:
                            raise ValueError(f"Gemini geçersiz yanıt döndürdü: {raw[:200]}")
                        chunk_scores = json.loads(match.group())
                        if len(chunk_scores) != len(chunk):
                            raise ValueError(f"Gemini {len(chunk)} metin için {len(chunk_scores)} skor döndürdü.")
                        all_chunk_scores.extend(chunk_scores)
                except Exception as e:
                    raise HTTPException(400, f"Gemini hatası: {str(e)}")
                # Sonuçları birleştir
                for idx, score in zip(non_empty_indices, all_chunk_scores):
                    scores[idx] = round(float(score), 4)
                # Boş metinlere 0.5
                for i in range(len(scores)):
                    if scores[i] is None:
                        scores[i] = 0.5
                df[score_col] = scores
                log.append(f"'{col}' → '{score_col}' duygu skoru eklendi (0-1, Gemini AI, {len(non_empty_indices)} metin değerlendirildi)")

            else:
                log.append(f"Bilinmeyen işlem atlandı: {op}")

        except Exception as e:
            raise HTTPException(400, f"İşlem hatası ({op}{', ' + col if col else ''}): {str(e)}")

    # ── Otomatik dtype yeniden çıkarımı ─────────────────────────────────────
    # Satır silme işlemlerinden sonra metin olarak kalan sütunlar aslında
    # sayısal olabilir (örn: Excel'deki açıklama satırı silindikten sonra).
    for _c in list(df.columns):
        if df[_c].dtype == object:
            converted = pd.to_numeric(df[_c], errors="coerce")
            # Sadece mevcut NaN olmayan değerlerin hepsini dönüştürebildiysek uygula
            original_non_null = df[_c].notna().sum()
            converted_non_null = converted.notna().sum()
            if original_non_null > 0 and converted_non_null == original_non_null:
                df[_c] = converted

    sessions.update(sid, df=df, result_df=None, result_metadata=None, result_info=None)
    return {"data_info": _data_info(df), "log": log}


# ── recommendations ──────────────────────────────────────────────────────────

@app.get("/api/session/{sid}/profile")
def get_profile(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    df = sess["df"]
    try:
        recs = recommend_methods(df)
        table = build_recommendation_table(recs["recommendations"], METHODS_REGISTRY)
        recs_serializable = []
        for r in recs["recommendations"]:
            recs_serializable.append({
                "id": r["id"],
                "oncelik": int(r["oncelik"]),
                "gerekce": r["gerekce"],
                "name": METHODS_REGISTRY[r["id"]].METHOD_INFO.get("name_tr", r["id"]) if r["id"] in METHODS_REGISTRY else r["id"],
            })
        profile = recs["profile"]
        # make profile JSON-safe
        safe_profile = {}
        for k, v in profile.items():
            if isinstance(v, (np.integer,)):
                safe_profile[k] = int(v)
            elif isinstance(v, (np.floating,)):
                safe_profile[k] = float(v)
            elif isinstance(v, (np.bool_,)):
                safe_profile[k] = bool(v)
            elif isinstance(v, dict):
                # per_col_missing
                safe_profile[k] = {kk: float(vv) for kk, vv in v.items()}
            else:
                safe_profile[k] = v
        return {
            "profile": safe_profile,
            "mechanism": recs["mechanism"],
            "mcar": recs.get("mcar", {}),
            "recommendations": recs_serializable,
        }
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, str(e))


# ── methods ──────────────────────────────────────────────────────────────────

@app.get("/api/methods")
def list_methods():
    result = []
    for mid, module in METHODS_REGISTRY.items():
        info = module.METHOD_INFO.copy()
        info["id"] = mid
        result.append(info)
    return result


@app.get("/api/methods/{mid}")
def get_method(mid: str):
    if mid not in METHODS_REGISTRY:
        raise HTTPException(404, "Method not found")
    module = METHODS_REGISTRY[mid]
    info = module.METHOD_INFO.copy()
    info["id"] = mid
    info["default_params"] = module.DEFAULT_PARAMS
    info["param_schema"] = _param_schema(module, mid)
    # Detaylı açıklama ve matematiksel içerik
    desc_extra = METHOD_DESCRIPTIONS.get(mid, {})
    info["pros"]        = desc_extra.get("pros",  info.get("pros", []))
    info["cons"]        = desc_extra.get("cons",  info.get("cons", []))
    info["reference"]   = desc_extra.get("reference", info.get("reference", ""))
    info["math_detail"] = MATH_DETAILS.get(mid, "")
    return info


# ── apply method ─────────────────────────────────────────────────────────────

class ApplyRequest(BaseModel):
    params: Dict[str, Any] = {}


@app.post("/api/session/{sid}/apply/{mid}")
def apply_method(sid: str, mid: str, body: ApplyRequest):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess["df"], pd.DataFrame):
        raise HTTPException(404, "No data")
    if mid not in METHODS_REGISTRY:
        raise HTTPException(404, "Method not found")

    module = METHODS_REGISTRY[mid]
    # merge with defaults, coerce types
    params = dict(module.DEFAULT_PARAMS)
    for k, v in body.params.items():
        if k in params:
            orig = params[k]
            try:
                if isinstance(orig, bool):
                    params[k] = bool(v)
                elif isinstance(orig, int):
                    params[k] = int(v)
                elif isinstance(orig, float):
                    params[k] = float(v)
                else:
                    params[k] = v
            except Exception:
                params[k] = v
        else:
            params[k] = v

    try:
        df_result, metadata = module.apply(sess["df"].copy(), params)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, f"Method error: {e}")

    total_filled = int(sess["df"].isna().sum().sum()) - int(df_result.isna().sum().sum())
    info = {
        "method_id": mid,
        "method_name": module.METHOD_INFO.get("name_tr", mid),
        "total_filled": total_filled,
        "remaining_missing": int(df_result.isna().sum().sum()),
    }
    sessions.update(sid, result_df=df_result, result_metadata=metadata, result_info=info, selected_method=mid)
    return {"ok": True, **info}


# ── result ───────────────────────────────────────────────────────────────────

@app.get("/api/session/{sid}/result/preview")
def result_preview(sid: str, n: int = 50):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess.get("result_df"), pd.DataFrame):
        raise HTTPException(404, "No result")
    return _df_to_json(sess["result_df"].head(n))


@app.get("/api/session/{sid}/result/info")
def result_info(sid: str):
    sess = sessions.get(sid)
    if sess is None or sess.get("result_info") is None:
        raise HTTPException(404, "No result")
    return sess["result_info"]


@app.get("/api/session/{sid}/result/charts/distributions")
def result_distributions(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess.get("result_df"), pd.DataFrame):
        raise HTTPException(404, "No result")
    df_orig = sess["df"]
    df_res = sess["result_df"]

    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    num_cols = df_orig.select_dtypes(include="number").columns.tolist()[:6]
    if not num_cols:
        return {"figures": []}

    figs = []
    for col in num_cols:
        fig = go.Figure()
        fig.add_trace(go.Histogram(x=df_orig[col].dropna(), name="Orijinal", opacity=0.6,
                                   marker_color="#64748b"))
        fig.add_trace(go.Histogram(x=df_res[col].dropna(), name="Sonuc", opacity=0.6,
                                   marker_color="#3b82f6"))
        fig.update_layout(
            title=col,
            barmode="overlay",
            height=260,
            margin=dict(l=40, r=20, t=40, b=40),
            paper_bgcolor="white",
            plot_bgcolor="#f8fafc",
            font=dict(family="Roboto", size=12),
            legend=dict(orientation="h", y=-0.2),
        )
        figs.append(_fig_to_json(fig))
    return {"figures": figs}


@app.get("/api/session/{sid}/result/charts/correlation")
def result_correlation(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess.get("result_df"), pd.DataFrame):
        raise HTTPException(404, "No result")
    df = sess["result_df"]
    num_cols = df.select_dtypes(include="number").columns.tolist()
    if len(num_cols) < 2:
        return {"figure": None}

    import plotly.graph_objects as go
    corr = df[num_cols].corr().round(2)
    fig = go.Figure(go.Heatmap(
        z=corr.values.tolist(),
        x=corr.columns.tolist(),
        y=corr.index.tolist(),
        colorscale="RdBu",
        zmid=0,
        text=corr.values.round(2).astype(str).tolist(),
        texttemplate="%{text}",
    ))
    fig.update_layout(
        title="Korelasyon Matrisi (Sonuc)",
        height=450,
        margin=dict(l=60, r=20, t=50, b=60),
        paper_bgcolor="white",
        font=dict(family="Roboto", size=12),
    )
    return {"figure": _fig_to_json(fig)}


# ── export ───────────────────────────────────────────────────────────────────

@app.get("/api/session/{sid}/export/csv")
async def export_csv(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess.get("result_df"), pd.DataFrame):
        raise HTTPException(404, "No result")
    df_snap = sess["result_df"].copy()
    loop = asyncio.get_event_loop()
    buf = await loop.run_in_executor(_executor, lambda: df_snap.to_csv(index=False).encode("utf-8"))
    return StreamingResponse(
        io.BytesIO(buf),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=imputed_data.csv"},
    )


@app.get("/api/session/{sid}/export/excel")
async def export_excel(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess.get("result_df"), pd.DataFrame):
        raise HTTPException(404, "No result")
    orig_snap = sess["df"].copy()
    res_snap = sess["result_df"].copy()
    loop = asyncio.get_event_loop()
    buf = await loop.run_in_executor(_executor, lambda: get_excel_download(orig_snap, res_snap))
    return StreamingResponse(
        io.BytesIO(buf if isinstance(buf, bytes) else buf.encode()),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=imputed_data.xlsx"},
    )


@app.get("/api/session/{sid}/export/report")
async def export_report(sid: str):
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess.get("result_df"), pd.DataFrame):
        raise HTTPException(404, "No result")
    orig_snap = sess["df"].copy()
    res_snap = sess["result_df"].copy()
    info = sess.get("result_info", {})
    loop = asyncio.get_event_loop()
    buf = await loop.run_in_executor(_executor, lambda: get_report_download(orig_snap, res_snap, info))
    return StreamingResponse(
        io.BytesIO(buf if isinstance(buf, bytes) else buf.encode()),
        media_type="text/plain",
        headers={"Content-Disposition": "attachment; filename=report.txt"},
    )


@app.get("/api/session/{sid}/export/prep/csv")
async def export_prep_csv(sid: str):
    """Ön işlenmiş (mevcut) veriyi CSV olarak indir."""
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess.get("df"), pd.DataFrame):
        raise HTTPException(404, "No data")
    df_snap = sess["df"].copy()
    loop = asyncio.get_event_loop()
    buf = await loop.run_in_executor(_executor, lambda: df_snap.to_csv(index=False).encode("utf-8"))
    return StreamingResponse(
        io.BytesIO(buf),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=preprocessed_data.csv"},
    )


@app.get("/api/session/{sid}/export/prep/excel")
async def export_prep_excel(sid: str):
    """Ön işlenmiş (mevcut) veriyi Excel olarak indir."""
    sess = sessions.get(sid)
    if sess is None or not isinstance(sess.get("df"), pd.DataFrame):
        raise HTTPException(404, "No data")
    df_snap = sess["df"].copy()
    loop = asyncio.get_event_loop()

    def _to_excel() -> bytes:
        buf = io.BytesIO()
        df_snap.to_excel(buf, index=False)
        return buf.getvalue()

    buf = await loop.run_in_executor(_executor, _to_excel)
    return StreamingResponse(
        io.BytesIO(buf),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=preprocessed_data.xlsx"},
    )
