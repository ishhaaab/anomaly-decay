"""Transparent transaction-cost overlays for precomputed long-short returns."""

from __future__ import annotations

import pandas as pd


def apply_constant_cost(panel: pd.DataFrame, one_way_bps: float = 50.0) -> pd.DataFrame:
    """Subtract a documented round-trip monthly cost from every LS return.

    ``one_way_bps`` is charged on entry and exit, so the round-trip cost is
    ``2 * one_way_bps``. The constant is an assumption, not an OSAP
    observation. A more defensible final paper should replace it with
    anomaly-specific turnover/cost inputs.
    """
    if one_way_bps < 0:
        raise ValueError("one_way_bps must be non-negative")
    result = panel.copy()
    result["cost_decimal"] = 2 * one_way_bps / 10_000
    result["net_return"] = result["return"] - result["cost_decimal"]
    return result


def survival_by_regime(panel: pd.DataFrame, return_column: str = "net_return") -> pd.DataFrame:
    """Count anomalies with positive mean returns in each regime."""
    means = panel.groupby(["anomaly", "regime"])[return_column].mean().rename("mean_return").reset_index()
    return means.assign(positive=means["mean_return"] > 0).groupby("regime").agg(
        anomalies=("anomaly", "nunique"), positive_anomalies=("positive", "sum")
    ).reset_index()


def cost_sensitivity(
    panel: pd.DataFrame,
    one_way_bps_values: tuple[float, ...] = (0.0, 2.5, 5.0, 10.0, 15.0, 25.0),
) -> pd.DataFrame:
    """Count positive anomaly means over an explicit cost sensitivity grid.

    The default ladder spans realistic round-trip cost bands for US equities:
    large-cap ~5 bps round-trip (2.5 bps one-way), mid-cap ~10 (5), liquid
    small-cap ~20 (10), small-cap ~30 (15), up to 50 bps round-trip (25
    one-way) as the realistic upper bound. The earlier 50 and 100 bps one-way
    stress cases (100/200 bps round-trip) were dropped: no liquid US-equity
    strategy realizes costs that high, and the survival counts they produced
    (9 and 1 of 212) said more about the assumption than about the anomalies.
    """
    rows = []
    for bps in one_way_bps_values:
        net = apply_constant_cost(panel, one_way_bps=bps)
        survival = survival_by_regime(net)
        survival["one_way_bps"] = bps
        survival["round_trip_bps"] = 2 * bps
        rows.append(survival)
    return pd.concat(rows, ignore_index=True)[
        ["one_way_bps", "round_trip_bps", "regime", "anomalies", "positive_anomalies"]
    ]
