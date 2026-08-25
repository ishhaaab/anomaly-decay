"""Baseline McLean-Pontiff panel regression."""

from __future__ import annotations

import pandas as pd
from linearmodels.panel import PanelOLS
import statsmodels.api as sm


def fit_mp_regression(panel: pd.DataFrame):
    """Fit anomaly fixed-effects regression with month-clustered SEs."""
    required = {"anomaly", "month", "return", "post_sample", "post_publication"}
    missing = required - set(panel.columns)
    if missing:
        raise ValueError(f"Panel is missing columns: {sorted(missing)}")
    if panel["anomaly"].nunique() < 2:
        raise ValueError(
            "fit_mp_regression requires at least two anomalies; "
            "the Phase 0 single-anomaly slice is for validation only."
        )
    data = panel.dropna(subset=["return"]).copy()
    data["month"] = pd.to_datetime(data["month"])
    data = data.set_index(["anomaly", "month"])
    model = PanelOLS(
        data["return"],
        data[["post_sample", "post_publication"]],
        entity_effects=True,
        drop_absorbed=True,
    )
    return model.fit(cov_type="clustered", cluster_time=True)


def fit_factor_controls(panel: pd.DataFrame, factors: pd.DataFrame):
    """Fit pooled anomaly returns with Ken French factor controls.

    ``factors`` is expected to be the monthly table returned by
    ``download_french_factors``. The French library reports percentage points;
    this function converts numeric factor columns to decimals.
    """
    if not isinstance(factors.index, pd.PeriodIndex):
        factor_data = factors.copy()
        factor_data.index = pd.to_datetime(factor_data.index).to_period("M")
    else:
        factor_data = factors.copy()
    factor_data = factor_data.apply(pd.to_numeric, errors="coerce") / 100.0
    data = panel.copy()
    data["period"] = pd.to_datetime(data["month"]).dt.to_period("M")
    data = data.merge(factor_data, left_on="period", right_index=True, how="inner")
    factor_columns = list(factor_data.columns)
    if not factor_columns:
        raise ValueError("No numeric factor columns were available")
    design = pd.concat(
        [data[factor_columns], pd.get_dummies(data["anomaly"], drop_first=True, dtype=float)],
        axis=1,
    )
    design = sm.add_constant(design.astype(float))
    return sm.OLS(data["return"].astype(float), design).fit(cov_type="HAC", cov_kwds={"maxlags": 3})


def factor_alpha_table(panel: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    """Per-anomaly Fama-French five-factor alpha with Newey-West standard errors.

    The French 5-factor series starts in July 1963, so months before that are
    dropped by the inner join; the reported ``n`` makes the effective window
    visible per anomaly. Returns and factors are decimal units.
    """
    factor_data = factors.copy()
    if not isinstance(factor_data.index, pd.PeriodIndex):
        factor_data.index = pd.to_datetime(factor_data.index.astype(str)).to_period("M")
    factor_data = factor_data.apply(pd.to_numeric, errors="coerce").drop(columns=["RF"], errors="ignore") / 100.0
    data = panel.copy()
    data["period"] = pd.to_datetime(data["month"]).dt.to_period("M")
    rows = []
    for anomaly, group in data.groupby("anomaly"):
        merged = group.merge(factor_data, left_on="period", right_index=True, how="inner").dropna(subset=["return"])
        design = sm.add_constant(merged[list(factor_data.columns)].astype(float))
        result = sm.OLS(merged["return"].astype(float), design).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
        rows.append(
            {
                "anomaly": anomaly,
                "n": int(result.nobs),
                "alpha_pct_per_month": float(result.params["const"]) * 100,
                "alpha_tstat": float(result.tvalues["const"]),
                "alpha_pvalue": float(result.pvalues["const"]),
                "r2": float(result.rsquared),
            }
        )
    return pd.DataFrame(rows)
