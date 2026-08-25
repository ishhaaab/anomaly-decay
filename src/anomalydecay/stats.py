"""Multiple-testing and decay statistics with conservative validity checks."""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests


def benjamini_hochberg(pvalues: pd.Series, alpha: float = 0.05) -> pd.DataFrame:
    """Return BH-adjusted p-values and rejection flags."""
    values = pd.to_numeric(pvalues, errors="raise").to_numpy()
    reject, adjusted, _, _ = multipletests(values, alpha=alpha, method="fdr_bh")
    return pd.DataFrame({"pvalue": values, "pvalue_bh": adjusted, "reject_bh": reject}, index=pvalues.index)


def anomaly_mean_tests(panel: pd.DataFrame, regime: str = "in_sample") -> pd.DataFrame:
    """Compute one-sample mean tests by anomaly for descriptive screening."""
    from scipy import stats

    rows = []
    for anomaly, group in panel.loc[panel["regime"].eq(regime)].groupby("anomaly"):
        values = group["return"].dropna()
        test = stats.ttest_1samp(values, 0) if len(values) >= 2 else None
        rows.append({"anomaly": anomaly, "n": len(values), "mean": values.mean(), "tstat": test.statistic if test else np.nan, "pvalue": test.pvalue if test else np.nan})
    result = pd.DataFrame(rows).set_index("anomaly")
    if not result.empty:
        adjusted = benjamini_hochberg(result["pvalue"].fillna(1.0)).drop(columns="pvalue")
        result = result.join(adjusted)
    return result.reset_index()


def estimate_half_life(panel: pd.DataFrame, min_observations: int = 24) -> pd.DataFrame:
    """Estimate log-absolute-return decay after publication when identifiable.

    This is a descriptive diagnostic, not a structural model: zeros and
    non-positive slopes are reported as unavailable rather than fabricated.
    """
    rows = []
    for anomaly, group in panel.groupby("anomaly"):
        data = group.loc[group["post_publication"] & (group["event_month"] >= 0), ["event_month", "return"]].dropna()
        data = data.loc[data["return"].abs() > 0]
        if len(data) < min_observations:
            rows.append({"anomaly": anomaly, "n": len(data), "half_life_months": np.nan})
            continue
        slope, intercept = np.polyfit(data["event_month"], np.log(data["return"].abs()), 1)
        half_life = -np.log(2) / slope if slope < 0 else np.nan
        rows.append({"anomaly": anomaly, "n": len(data), "log_abs_slope": slope, "half_life_months": half_life})
    return pd.DataFrame(rows)
