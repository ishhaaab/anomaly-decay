"""Anomaly panel construction and publication-regime classification."""

from __future__ import annotations

import pandas as pd


STARTER_PREDICTORS = [
    "BM", "Mom12m", "Mom6m", "STreversal", "LTreversal", "Size", "Accruals",
    "AbnormalAccruals", "AssetGrowth", "Investment", "BookLeverage", "Cash",
    "CashProd", "CF", "cfp", "ChProf", "DolVol", "EarningsSurprise",
    "GrossProf", "IdioVol", "Illiquidity", "IndMom", "Leverage", "MaxRet",
    "NOA", "OperProf", "R1M", "ROA", "ROE", "ShareIss1",
]


def build_panel(returns: pd.DataFrame, documentation: pd.DataFrame) -> pd.DataFrame:
    """Join canonical returns to OSAP date metadata and classify every row."""
    required = {"Acronym", "SampleStartYear", "SampleEndYear", "Year"}
    missing = required - set(documentation.columns)
    if missing:
        raise ValueError(f"OSAP documentation is missing columns: {sorted(missing)}")
    metadata = documentation[["Acronym", "SampleStartYear", "SampleEndYear", "Year"]].rename(
        columns={"Acronym": "anomaly", "SampleStartYear": "sample_start_year", "Year": "publication_year"}
    )
    result = returns.merge(metadata, on="anomaly", how="left", validate="many_to_one")
    if result[["sample_start_year", "SampleEndYear", "publication_year"]].isna().any().any():
        raise ValueError("Selected returns have incomplete OSAP date metadata")
    parts = []
    for _, group in result.groupby("anomaly", sort=False):
        parts.append(
            classify_regimes(
                group[["anomaly", "month", "return", "sample_start_year"]],
                sample_end_year=int(group["SampleEndYear"].iloc[0]),
                publication_year=int(group["publication_year"].iloc[0]),
            )
        )
    return pd.concat(parts, ignore_index=True)


def pre_sample_start_mask(panel: pd.DataFrame) -> pd.Series:
    """Boolean mask for months before the documented original-paper sample start.

    OSAP replications often extend earlier than the source paper's window
    (e.g., BM series from 1951 vs documented start 1962). The baseline keeps
    those months in the pre-publication baseline; this mask supports the
    documented-window-only robustness cut.
    """
    starts = pd.to_datetime(
        panel["sample_start_year"].astype("Int64").astype(str) + "-01-01", errors="coerce"
    )
    return panel["month"] < starts


def event_time_summary(panel: pd.DataFrame, lower: int = -60, upper: int = 60) -> pd.DataFrame:
    """Average event-time returns and retain the number of contributing anomalies."""
    event = panel.loc[panel["event_month"].between(lower, upper)]
    return event.groupby("event_month")["return"].agg(mean="mean", count="count", anomalies="nunique").reset_index()


def select_predictors(documentation: pd.DataFrame, portfolio_frame: pd.DataFrame) -> list[str]:
    """Intersection of documented acronyms and predictors having LS rows."""
    ls_names = set(
        portfolio_frame.loc[portfolio_frame["port"].astype(str).eq("LS"), "signalname"].unique()
    )
    documented = set(documentation["Acronym"])
    return sorted(ls_names & documented)


def drop_thin_in_sample(panel: pd.DataFrame, min_in_sample_obs: int = 24) -> tuple[pd.DataFrame, list[str]]:
    """Exclude anomalies with too few in-sample months; return kept panel and dropped names."""
    counts = panel.loc[panel["regime"].eq("in_sample")].groupby("anomaly").size()
    keep = counts[counts >= min_in_sample_obs].index
    dropped = sorted(set(panel["anomaly"]) - set(keep))
    return panel.loc[panel["anomaly"].isin(keep)].copy(), dropped


def classify_regimes(
    returns: pd.DataFrame,
    sample_end_year: int,
    publication_year: int,
    publication_month: int = 1,
) -> pd.DataFrame:
    """Add MP regime flags using an explicit publication-date convention.

    OSAP documents publication year, not necessarily publication month. Phase 0
    therefore uses January of that year and records the convention in the data.
    The sample-end boundary is the end of the documented sample year.

    Regime boundaries are compared as calendar periods (``to_period("M")``),
    not raw timestamps: OSAP month labels are last-*trading*-day timestamps
    (e.g. 1998-01-30), so a timestamp comparison against a month-end boundary
    would misclassify the publication month itself for months whose last
    trading day precedes the calendar month-end.
    """
    required = {"anomaly", "month", "return"}
    missing = required - set(returns.columns)
    if missing:
        raise ValueError(f"Returns are missing columns: {sorted(missing)}")
    if not 1 <= publication_month <= 12:
        raise ValueError("publication_month must be between 1 and 12")

    result = returns.copy()
    result["month"] = pd.to_datetime(result["month"], errors="raise")
    publication_date = pd.Timestamp(publication_year, publication_month, 1) + pd.offsets.MonthEnd(0)
    sample_end = pd.Timestamp(sample_end_year, 12, 31)
    result["sample_end"] = sample_end
    result["publication_date"] = publication_date
    month_period = result["month"].dt.to_period("M")
    result["regime"] = "in_sample"
    result.loc[month_period > sample_end.to_period("M"), "regime"] = "post_sample_pre_publication"
    result.loc[month_period >= publication_date.to_period("M"), "regime"] = "post_publication"
    result["post_sample"] = result["regime"].ne("in_sample")
    result["post_publication"] = result["regime"].eq("post_publication")
    result["event_month"] = (
        (result["month"].dt.year - publication_date.year) * 12
        + result["month"].dt.month - publication_date.month
    )
    return result
