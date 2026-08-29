"""Multiple-testing and decay statistics with conservative validity checks."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests


def _fit_exponential_decay(time_vals: np.ndarray, return_vals: np.ndarray):
    """Fit E[r_t] = a * exp(b * t) by nonlinear least squares.

    Returns (a, b, b_se, tstat) where ``b_se`` is the Newey-West (HAC) robust
    standard error of the decay rate ``b`` (autocorrelation- and
    heteroskedasticity-corrected), and ``tstat = b / b_se``.
    """
    def model(t, a, b):
        return a * np.exp(b * t)

    popt, _ = curve_fit(model, time_vals, return_vals, p0=(float(np.mean(return_vals)), -1e-3), maxfev=20000)
    a, b = float(popt[0]), float(popt[1])
    # Gauss-Newton linearization: the NLS regressors are the Jacobian columns
    # of the model evaluated at the solution, so a HAC OLS on them gives the
    # robust covariance of the NLS estimates.
    design = np.column_stack([np.exp(b * time_vals), a * time_vals * np.exp(b * time_vals)])
    ols = sm.OLS(return_vals, design).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    b_se = float(ols.bse[1])
    if not np.isfinite(b_se) or b_se <= 0:
        raise ValueError("zero or non-finite HAC standard error for decay rate")
    return a, b, b_se, b / b_se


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
    min_decay_tstat: float = -1.96,
) -> pd.DataFrame:
    """Estimate the post-publication half-life of the mean return.

    Fits an exponential decay of the mean long-short return *level* to
    post-publication months (event_month >= 0):  E[r_t] = a * exp(b * t) with
    b < 0, estimated by nonlinear least squares. The decay rate standard error
    is Newey-West (HAC) robust to autocorrelation and heteroskedasticity. A
    half-life (the time for the mean to halve, -ln(2)/b) is reported only when
    a > 0, b < 0, and the HAC t-statistic for b <= ``min_decay_tstat``
    (default -1.96). Identified half-lives are additionally flagged as
    ``extrapolated`` (with ``observed_span_months``) when the half-life exceeds
    the length of the observed post-publication window, so such values can be
    shown as projections rather than measured decays. This replaces the earlier
    log|return| model, which measured shrinkage of absolute-return magnitude
    (dominated by small-|r| months) rather than decay of the mean. Unidentifiable
    fits are reported as missing, never imputed.
    """
    rows = []
    for anomaly, group in panel.groupby("anomaly"):
        data = group.loc[
            group["post_publication"] & (group["event_month"] >= 0), ["event_month", "return"]
        ].dropna()
        return_vals = data["return"].to_numpy(dtype=float)
        time_vals = data["event_month"].to_numpy(dtype=float)
        n = len(return_vals)
        observed_span = float(time_vals.max() - time_vals.min()) if n else np.nan
        base = {"anomaly": anomaly, "n": n, "decay_rate": np.nan,
                "decay_rate_tstat": np.nan, "half_life_months": np.nan,
                "observed_span_months": observed_span, "extrapolated": False}
        if n < min_observations:
            rows.append({**base, "fit_status": "insufficient_observations"})
            continue
        if np.ptp(return_vals) == 0:
            rows.append({**base, "fit_status": "degenerate_input"})
            continue
        try:
            a, b, _b_se, tstat = _fit_exponential_decay(time_vals, return_vals)
        except Exception:
            rows.append({**base, "fit_status": "fit_failed"})
            continue
        identified = a > 0 and b < 0 and tstat <= min_decay_tstat
        hl = -np.log(2) / b if identified else np.nan
        # A half-life beyond the length of the observed post-publication window
        # is a projection of the fitted line, not a measured decay: the "half"
        # never actually occurs inside the data. Flag it so it can be shown
        # distinctly rather than as an equally-anchored point estimate.
        extrapolated = bool(identified and np.isfinite(hl) and hl > observed_span)
        rows.append(
            {
                **base,
                "decay_rate": b,
                "decay_rate_tstat": tstat,
                "half_life_months": hl,
                "extrapolated": extrapolated,
                "fit_status": "identified" if identified else "not_identified",
            }
        )
    return pd.DataFrame(rows)
