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
    data = panel.copy()
    data["month"] = pd.to_datetime(data["month"])
    if data.duplicated(subset=["anomaly", "month"]).any():
        raise ValueError("Duplicate anomaly-month rows in regression input")
    data = data.dropna(subset=["return"]).set_index(["anomaly", "month"]).sort_index()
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
    the inner join; the reported ``n`` is the actual estimation sample (rows
    with missing/non-finite returns or factors are dropped before counting).
    Pre-fit validation: designs below ``min_observations``, below full column
    rank, or containing non-finite values return NaN estimates with an
    explicit ``fit_status`` instead of raising or fitting degenerate models.
    """
    factor_data = factors.copy()
    if not isinstance(factor_data.index, pd.PeriodIndex):
        factor_data.index = pd.to_datetime(factor_data.index.astype(str)).to_period("M")
    factor_data = factor_data.apply(pd.to_numeric, errors="coerce").drop(columns=["RF"], errors="ignore") / 100.0
    factor_columns = list(factor_data.columns)
    data = panel.copy()
    data["period"] = pd.to_datetime(data["month"]).dt.to_period("M")
    rows = []
    for anomaly, group in data.groupby("anomaly"):
        merged = group.merge(factor_data, left_on="period", right_index=True, how="inner")
        merged = merged.dropna(subset=["return"] + factor_columns)
        base = {"anomaly": anomaly, "n": int(len(merged))}
        if len(merged) < max(min_observations, len(factor_columns) + 2):
            rows.append({**base, "alpha_pct_per_month": np.nan, "alpha_tstat": np.nan,
                         "alpha_pvalue": np.nan, "r2": np.nan, "fit_status": "insufficient_observations"})
            continue
        exog = merged[factor_columns].to_numpy(dtype=float)
        if not np.isfinite(exog).all() or not np.isfinite(merged["return"].to_numpy(dtype=float)).all():
            rows.append({**base, "alpha_pct_per_month": np.nan, "alpha_tstat": np.nan,
                         "alpha_pvalue": np.nan, "r2": np.nan, "fit_status": "non_finite_input"})
            continue
        if np.linalg.matrix_rank(exog) < len(factor_columns):
            rows.append({**base, "alpha_pct_per_month": np.nan, "alpha_tstat": np.nan,
                         "alpha_pvalue": np.nan, "r2": np.nan, "fit_status": "rank_deficient"})
            continue
        design = sm.add_constant(pd.DataFrame(exog, columns=factor_columns, index=merged.index).astype(float))
        result = sm.OLS(merged["return"].astype(float), design).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
        if "const" not in result.params or not (
            np.isfinite(result.params.to_numpy()).all() and np.isfinite(result.tvalues.to_numpy()).all()
        ):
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
