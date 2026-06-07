"""
Export helpers: CSV bytes, Excel bytes with highlighted cells, TXT report.
"""
import io
import datetime
import pandas as pd
import numpy as np


def get_csv_download(df: pd.DataFrame) -> bytes:
    """Return UTF-8 CSV bytes for st.download_button."""
    return df.to_csv(index=False).encode("utf-8")


def get_excel_download(original: pd.DataFrame, result: pd.DataFrame) -> bytes:
    """
    Return Excel bytes where imputed cells (originally missing) are
    highlighted with a yellow background.
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import PatternFill, Font
        from openpyxl.utils.dataframe import dataframe_to_rows
    except ImportError:
        return get_csv_download(result)

    wb = Workbook()
    ws = wb.active
    ws.title = "Doldurulmuş Veri"

    yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
    header_font = Font(bold=True)

    was_missing = original.isnull()

    rows = list(dataframe_to_rows(result, index=False, header=True))
    for r_idx, row in enumerate(rows):
        for c_idx, value in enumerate(row):
            cell = ws.cell(row=r_idx + 1, column=c_idx + 1, value=value)
            if r_idx == 0:
                cell.font = header_font
            elif r_idx > 0:
                col_name = result.columns[c_idx] if c_idx < len(result.columns) else None
                if col_name and col_name in was_missing.columns:
                    data_row = r_idx - 1
                    value = cell.value
                    if data_row < len(was_missing) and was_missing.iloc[data_row][col_name] and value is not None and str(value).strip() != "":
                        cell.fill = yellow_fill

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()


def get_report_download(
    original: pd.DataFrame,
    result: pd.DataFrame,
    result_info: dict,
) -> bytes:
    """Return a plain-text analysis report as bytes."""
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    method_id = result_info.get("method_id", "N/A")
    method_name = result_info.get("method_name", "N/A")
    params = result_info.get("params", {})
    metadata = result_info.get("metadata", {})

    original_missing = int(original.isnull().sum().sum())
    result_missing = int(result.isnull().sum().sum())
    imputed = original_missing - result_missing

    num_cols = original.select_dtypes(include=[np.number]).columns.tolist()
    stats_lines = []
    for col in num_cols:
        if col in result.columns:
            o_mean = original[col].mean()
            r_mean = result[col].mean()
            o_std = original[col].std()
            r_std = result[col].std()
            stats_lines.append(
                f"  {col:30s}  mean: {o_mean:8.4f} → {r_mean:8.4f}   "
                f"std: {o_std:8.4f} → {r_std:8.4f}"
            )

    lines = [
        "=" * 70,
        "        EKSİK VERİ ANALİZİ RAPORU",
        "=" * 70,
        f"Rapor tarihi    : {now}",
        f"Kullanılan metod: {method_id} — {method_name}",
        "",
        "─── VERİ BİLGİSİ ──────────────────────────────────────────────────────",
        f"Orijinal boyut  : {original.shape[0]} satır × {original.shape[1]} sütun",
        f"Sonuç boyutu    : {result.shape[0]} satır × {result.shape[1]} sütun",
        f"Orijinal eksik  : {original_missing}",
        f"Doldurulmuş     : {imputed}",
        f"Kalan eksik     : {result_missing}",
        "",
        "─── PARAMETRELER ───────────────────────────────────────────────────────",
    ]
    for k, v in params.items():
        lines.append(f"  {k}: {v}")
    lines += [
        "",
        "─── HESAPLAMA META-VERİSİ ──────────────────────────────────────────────",
    ]
    for k, v in metadata.items():
        lines.append(f"  {k}: {v}")
    lines += [
        "",
        "─── İSTATİSTİKSEL ÖZET (sayısal sütunlar) ─────────────────────────────",
        f"  {'Sütun':30s}  {'Orijinal Ort':>12}  {'Dold. Ort':>12}  "
        f"{'Orijinal Std':>12}  {'Dold. Std':>12}",
    ] + stats_lines + [
        "",
        "=" * 70,
    ]
    return "\n".join(lines).encode("utf-8")
