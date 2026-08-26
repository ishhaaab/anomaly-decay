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


def anomaly_mean_tests(panel: pd.DataFrame, regime: str = "in_sample", min_observations: int = 2) -> pd.DataFrame:
    """Compute one-sample mean tests by anomaly for descriptive screening.

    Input contract: callers wanting the paper's numbers must pass a panel
    already filtered by ``drop_thin_in_sample`` (>=24 in-sample months); this
    function's own ``min_observations`` gate only guards degenerate series.
    """
    from scipy import stats

    rows = []
    for anomaly, group in panel.loc[panel["regime"].eq(regime)].groupby("anomaly"):
        values = group["return"].dropna()
        if len(values) < max(min_observations, 2):
            rows.append({"anomaly": anomaly, "n": len(values), "mean": values.mean() if len(values) else np.nan,
                         "tstat": np.nan, "pvalue": np.nan, "fit_status": "insufficient_observations"})
            continue
        if np.ptp(values.to_numpy(dtype=float)) == 0:
            rows.append({"anomaly": anomaly, "n": len(values), "mean": values.mean(),
                         "tstat": np.nan, "pvalue": np.nan, "fit_status": "degenerate_input"})
            continue
        test = stats.ttest_1samp(values, 0)
        if not (np.isfinite(test.statistic) and np.isfinite(test.pvalue)):
            rows.append({"anomaly": anomaly, "n": len(values), "mean": values.mean(),
                         "tstat": np.nan, "pvalue": np.nan, "fit_status": "degenerate_input"})
            continue
        rows.append({"anomaly": anomaly, "n": len(values), "mean": values.mean(),
                     "tstat": test.statistic, "pvalue": test.pvalue, "fit_status": "ok"})
    result = pd.DataFrame(rows).set_index("anomaly")
    if not result.empty:
        adjusted = benjamini_hochberg(result["pvalue"].fillna(1.0)).drop(columns="pvalue")
        result = result.join(adjusted)
    return result.reset_index()


def estimate_half_life(
    panel: pd.DataFrame,
    min_observations: int = 24,
    min_slope_tstat: float = -1.96,
) -> pd.DataFrame:
    """Estimate post-publication decay when it is statistically identified.

    Fits log|return| on event month per anomaly. A half-life is reported only
    when the slope is negative AND its t-statistic <= ``min_slope_tstat``
    (default -1.96): near-zero slopes otherwise yield economically meaningless
    half-lives (tens of thousands of months). Unidentifiable fits are reported
    as missing, never imputed.
    """
    from scipy import stats as sps

    rows = []
    for anomaly, group in panel.groupby("anomaly"):
        data = group.loc[group["post_publication"] & (group["event_month"] >= 0), ["event_month", "return"]].dropna()
        data = data.loc[data["return"].abs() > 0]
        if len(data) < min_observations:
            rows.append({"anomaly": anomaly, "n": len(data), "half_life_months": np.nan,
                         "fit_status": "insufficient_observations"})
            continue
        fit = sps.linregress(data["event_month"], np.log(data["return"].abs()))
        if not np.isfinite(fit.stderr) or fit.stderr <= 0:
            rows.append({"anomaly": anomaly, "n": len(data), "log_abs_slope": fit.slope,
                         "log_abs_slope_tstat": np.nan, "half_life_months": np.nan,
                         "fit_status": "zero_std_error"})
            continue
        tstat = fit.slope / fit.stderr
        if not np.isfinite(tstat):
            rows.append({"anomaly": anomaly, "n": len(data), "log_abs_slope": fit.slope,
                         "log_abs_slope_tstat": np.nan, "half_life_months": np.nan,
                         "fit_status": "degenerate_input"})
            continue
        identified = fit.slope < 0 and tstat <= min_slope_tstat
        rows.append(
            {
                "anomaly": anomaly,
                "n": len(data),
                "log_abs_slope": fit.slope,
                "log_abs_slope_tstat": tstat,
                "half_life_months": -np.log(2) / fit.slope if identified else np.nan,
                "fit_status": "identified" if identified else "slope_not_significant",
            }
        )
    return pd.DataFrame(rows)
