"""Baseline McLean-Pontiff panel regression."""

from __future__ import annotations

import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS
import statsmodels.api as sm


def fit_mp_regression(
    panel: pd.DataFrame,
    time_effects: bool = False,
    two_way_cluster: bool = False,
):
    """Fit anomaly fixed-effects regression with month-clustered SEs.

    ``time_effects`` adds calendar-month fixed effects (common shocks absorbed;
    regime dummies identified from cross-anomaly variation within months).
    ``two_way_cluster`` clusters standard errors by both anomaly and month.
    """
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
    data = data.set_index(["anomaly", "month"]).sort_index()
    if not data.index.is_unique:
        raise ValueError("Duplicate anomaly-month rows in regression input")
    model = PanelOLS(
        data["return"],
        data[["post_sample", "post_publication"]],
        entity_effects=True,
        time_effects=time_effects,
        drop_absorbed=True,
    )
    return model.fit(
        cov_type="clustered",
        cluster_time=True,
        cluster_entity=two_way_cluster,
    )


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


def factor_alpha_table(panel: pd.DataFrame, factors: pd.DataFrame, min_observations: int = 24) -> pd.DataFrame:
    """Per-anomaly Fama-French five-factor alpha with Newey-West standard errors.

    Per-anomaly estimation intentionally supports a single anomaly. The French
    5-factor series starts in July 1963, so months before that are dropped by
    the inner join; the reported ``n`` makes the effective window visible per
    anomaly. Anomalies with fewer than ``min_observations`` merged months, or
    non-finite fits (rank-deficient designs), are returned with NaN estimates
    and an explicit ``fit_status`` rather than silently fitted.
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
        base = {"anomaly": anomaly, "n": int(len(merged))}
        if len(merged) < max(min_observations, len(factor_data.columns) + 2):
            rows.append({**base, "alpha_pct_per_month": np.nan, "alpha_tstat": np.nan,
                         "alpha_pvalue": np.nan, "r2": np.nan, "fit_status": "insufficient_observations"})
            continue
        design = sm.add_constant(merged[list(factor_data.columns)].astype(float))
        result = sm.OLS(merged["return"].astype(float), design).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
        if not np.isfinite(result.params.to_numpy()).all() or not np.isfinite(result.tvalues.to_numpy()).all():
            rows.append({**base, "alpha_pct_per_month": np.nan, "alpha_tstat": np.nan,
                         "alpha_pvalue": np.nan, "r2": np.nan, "fit_status": "rank_deficient"})
            continue
        rows.append(
            {
                **base,
                "alpha_pct_per_month": float(result.params["const"]) * 100,
                "alpha_tstat": float(result.tvalues["const"]),
                "alpha_pvalue": float(result.pvalues["const"]),
                "r2": float(result.rsquared),
                "fit_status": "ok",
            }
        )
    return pd.DataFrame(rows)
