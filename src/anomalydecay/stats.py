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


def _bootstrap_decay_q975(
    time_vals: np.ndarray,
    return_vals: np.ndarray,
    a: float,
    b: float,
    n_reps: int = 999,
    block_length: int = 12,
    seed: int = 0,
) -> float:
    """97.5th percentile of the moving-block bootstrap distribution of ``b``.

    Resamples 12-month blocks of NLS residuals (in event-time order) around the
    fitted curve and refits with a warm start; returns q97.5 of the refitted
    decay rates, so ``q975 < 0`` means the resampled decay is negative at the
    5% level (percentile-interval criterion).

    Quantiles, not the sample standard deviation, are used as the spread
    summary: for outlier-dominated monthly long-short series the b* distribution
    is heavy-tailed (pathological refits put rare draws at extreme |b|), the
    sample std does not converge as replications grow, and a std-based
    t-statistic is unstable across seeds. Quantiles converge. Deterministic
    for a fixed seed.
    """
    def model(t, a_, b_):
        return a_ * np.exp(b_ * t)

    order = np.argsort(time_vals)
    t_sorted = time_vals[order]
    resid = return_vals[order] - a * np.exp(b * t_sorted)
    n = len(t_sorted)
    n_blocks = int(np.ceil(n / block_length))
    rng = np.random.default_rng(seed)
    draws = np.full(n_reps, np.nan)
    for i in range(n_reps):
        starts = rng.integers(0, n - block_length + 1, n_blocks)
        resampled = np.concatenate([resid[s : s + block_length] for s in starts])[:n]
        try:
            popt, _ = curve_fit(model, t_sorted, a * np.exp(b * t_sorted) + resampled, p0=(a, b), maxfev=5000)
            draws[i] = popt[1]
        except Exception:
            continue
    draws = draws[np.isfinite(draws)]
    if len(draws) < max(50, n_reps // 2):
        return np.nan
    return float(np.quantile(draws, 0.975))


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
    bootstrap_reps: int = 999,
    bootstrap_seeds: tuple[int, ...] = (0, 1, 2),
    min_half_life_months: float = 12.0,
) -> pd.DataFrame:
    """Estimate the post-publication half-life of the mean return.

    Fits an exponential decay of the mean long-short return *level* to
    post-publication months (event_month >= 0):  E[r_t] = a * exp(b * t) with
    b < 0, estimated by nonlinear least squares. A half-life (the time for the
    mean to halve, -ln(2)/b) is reported only when *all* identification checks
    clear:

    1. the Newey-West (HAC) t-statistic of the decay rate is at most
       ``min_decay_tstat`` (default -1.96);
    2. the 97.5th percentile of the moving-block bootstrap distribution of the
       decay rate (``_bootstrap_decay_q975``, ``bootstrap_reps`` replications,
       12-month blocks) is below zero for **every** seed in
       ``bootstrap_seeds`` — a seed ensemble, so identification cannot depend
       on the bootstrap draw. The percentile criterion is used because it
       converges under the heavy-tailed refit distributions that make a
       std-based bootstrap t unstable across seeds. The reported
       ``bootstrap_q975`` is the worst (largest) value across the ensemble;
    3. the implied half-life is at least ``min_half_life_months`` (default 12):
       monthly long-short data cannot distinguish a faster decay from a
       one-time level shift, so shorter implied half-lives are treated as
       outliers masquerading as decay.

    Identified half-lives are additionally flagged as ``extrapolated`` (with
    ``observed_span_months``) when the half-life exceeds the length of the
    observed post-publication window, so such values can be shown as
    projections rather than measured decays. Unidentifiable fits are reported
    as missing, never imputed.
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
                "decay_rate_tstat": np.nan, "bootstrap_q975": np.nan,
                "half_life_months": np.nan,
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
        row = {**base, "decay_rate": b, "decay_rate_tstat": tstat}
        asymptotic_pass = a > 0 and b < 0 and tstat <= min_decay_tstat
        if asymptotic_pass:
            q975s = [
                _bootstrap_decay_q975(
                    time_vals, return_vals, a, b,
                    n_reps=bootstrap_reps, seed=seed,
                )
                for seed in bootstrap_seeds
            ]
            worst_q975 = max(q975s) if all(np.isfinite(q) for q in q975s) else np.nan
            row["bootstrap_q975"] = worst_q975
            identified = bool(np.isfinite(worst_q975) and worst_q975 < 0)
        else:
            identified = False
        hl = -np.log(2) / b if identified else np.nan
        # A half-life faster than the measurement floor is an outlier artifact,
        # not a measurable decay (a one-time level shift fits as fast decay).
        if identified and np.isfinite(hl) and hl < min_half_life_months:
            identified = False
            hl = np.nan
        # A half-life beyond the length of the observed post-publication window
        # is a projection of the fitted line, not a measured decay: the "half"
        # never actually occurs inside the data. Flag it so it can be shown
        # distinctly rather than as an equally-anchored point estimate.
        extrapolated = bool(identified and np.isfinite(hl) and hl > observed_span)
        row["half_life_months"] = hl
        row["extrapolated"] = extrapolated
        row["fit_status"] = "identified" if identified else "not_identified"
        rows.append(row)
    return pd.DataFrame(rows)
