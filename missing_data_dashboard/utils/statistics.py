"""
Statistical summary utilities: KS test, t-test, metric cards.
"""
import pandas as pd
import numpy as np
from scipy import stats
from typing import List


def compute_stats_summary(
    original: pd.DataFrame,
    result: pd.DataFrame,
    num_cols: List[str],
) -> pd.DataFrame:
    """
    Per-column statistics comparing original vs imputed distributions.
    Returns a DataFrame with mean, std, KS-test p-value and t-test p-value.
    """
    rows = []
    for col in num_cols:
        if col not in result.columns:
            continue
        orig = original[col].dropna()
        res = result[col].dropna()
        if len(orig) < 2 or len(res) < 2:
            continue
        ks_stat, ks_p = stats.ks_2samp(orig, res)
        t_stat, t_p = stats.ttest_ind(orig, res, equal_var=False)
        rows.append({
            "Sütun": col,
            "Orijinal Ort.": round(float(orig.mean()), 4),
            "Doldurulmuş Ort.": round(float(res.mean()), 4),
            "Orijinal Std": round(float(orig.std()), 4),
            "Doldurulmuş Std": round(float(res.std()), 4),
            "KS-test p": round(float(ks_p), 4),
            "t-test p": round(float(t_p), 4),
        })
    return pd.DataFrame(rows)


def compute_metric_cards(
    original: pd.DataFrame,
    result: pd.DataFrame,
    num_cols: List[str],
) -> dict:
    """Return four headline metrics for the Results tab."""
    original_missing = int(original.isnull().sum().sum())
    result_missing = int(result.isnull().sum().sum())
    imputed = original_missing - result_missing

    mean_change_pct = None
    var_ratio_pct = None
    cols = [c for c in num_cols if c in result.columns]
    if cols:
        orig_means = original[cols].mean()
        res_means = result[cols].mean()
        denom = orig_means.replace(0, np.nan)
        mean_change_pct = round(float(abs((res_means - orig_means) / denom).mean() * 100), 2)

        orig_var = original[cols].var()
        res_var = result[cols].var()
        denom_v = orig_var.replace(0, np.nan)
        var_ratio_pct = round(float((res_var / denom_v).mean() * 100), 1)

    return {
        "original_missing": original_missing,
        "imputed_count": imputed,
        "mean_change_pct": mean_change_pct,
        "var_ratio_pct": var_ratio_pct,
    }
