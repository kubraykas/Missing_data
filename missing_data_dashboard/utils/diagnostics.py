"""
Diagnostic utilities: Little's MCAR test and missingness-rate helpers.
"""
import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, Any


def little_mcar_test(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Implement Little's (1988) MCAR test.

    The test statistic is:
        d² = Σ_j  n_j * (ȳ_j - μ̂)ᵀ Σ̂⁻¹_j (ȳ_j - μ̂)
    summed over all distinct missing-data patterns j.
    Under H₀ (MCAR) it follows χ²(df), where
        df = Σ_j (k_j - 1) and k_j is the number of observed variables in pattern j.
    """
    num_df = df.select_dtypes(include=[np.number])
    if num_df.shape[1] < 2:
        return {
            "chi2": None,
            "df": None,
            "p_value": None,
            "interpretation": "Test için en az 2 sayısal sütun gereklidir.",
        }

    cols = num_df.columns.tolist()
    n, p = num_df.shape

    # Grand means and covariance from available cases
    grand_mean = num_df.mean().values  # shape (p,)
    cov = num_df.cov().values           # shape (p,p)

    # Identify missingness patterns
    missing_indicator = num_df.isnull()
    pattern_labels = missing_indicator.apply(lambda row: tuple(row), axis=1)
    patterns = pattern_labels.unique()

    chi2_stat = 0.0
    dof = 0

    for pat in patterns:
        idx = pattern_labels == pat
        group = num_df.loc[idx]
        obs_mask = [not v for v in pat]  # True where observed
        if sum(obs_mask) == 0:
            continue
        obs_cols = [cols[i] for i, o in enumerate(obs_mask) if o]
        n_j = int(idx.sum())
        mean_j = group[obs_cols].mean().values

        obs_idx = [i for i, o in enumerate(obs_mask) if o]
        mu_j = grand_mean[obs_idx]
        sig_j = cov[np.ix_(obs_idx, obs_idx)]

        try:
            sig_j_inv = np.linalg.pinv(sig_j)
            diff = mean_j - mu_j
            chi2_stat += n_j * float(diff @ sig_j_inv @ diff)
            dof += len(obs_cols) - 1
        except Exception:
            continue

    if dof <= 0:
        return {
            "chi2": None, "df": None, "p_value": None,
            "interpretation": "Serbestlik derecesi hesaplanamadı.",
        }

    p_value = float(1 - stats.chi2.cdf(chi2_stat, dof))
    if p_value > 0.05:
        interp = (
            f"Veriler MCAR olabilir (χ²={chi2_stat:.3f}, df={dof}, p={p_value:.4f}). "
            "H₀ reddedilemiyor."
        )
    else:
        interp = (
            f"Veriler MCAR değil (χ²={chi2_stat:.3f}, df={dof}, p={p_value:.4f}). "
            "MAR veya MNAR olabilir."
        )
    return {"chi2": chi2_stat, "df": dof, "p_value": p_value, "interpretation": interp}
