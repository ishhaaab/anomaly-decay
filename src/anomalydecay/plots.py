"""Small plotting functions used by the research notebook and report."""

from __future__ import annotations

import matplotlib.pyplot as plt


def plot_event_time(summary, ax=None):
    ax = ax or plt.subplots(figsize=(10, 4))[1]
    ax.plot(summary["event_month"], summary["mean"] * 100)
    ax.axvline(0, color="black", linestyle="--", linewidth=1)
    ax.set(xlabel="Months relative to publication-month convention", ylabel="Mean monthly return (%)")
    return ax


def plot_half_lives(half_lives, ax=None):
    """Bar chart of identifiable half-life estimates; missing fits stay excluded."""
    ax = ax or plt.subplots(figsize=(10, 4))[1]
    identifiable = half_lives.dropna(subset=["half_life_months"]).sort_values("half_life_months")
    ax.bar(identifiable["anomaly"], identifiable["half_life_months"])
    ax.set(
        ylabel="Half-life (months)",
        title="Post-publication half-lives (decay significant at 5%)",
    )
    ax.tick_params(axis="x", rotation=90)
    return ax


def plot_survival_sensitivity(sensitivity, ax=None):
    """Grouped bars of positive-mean anomaly counts across the cost grid."""
    ax = ax or plt.subplots(figsize=(10, 4))[1]
    regimes = list(sensitivity["regime"].unique())
    bps_values = sorted(sensitivity["one_way_bps"].unique())
    width = 0.8 / len(regimes)
    for index, regime in enumerate(regimes):
        subset = sensitivity.loc[sensitivity["regime"].eq(regime)].sort_values("one_way_bps")
        positions = [position + index * width for position, _ in enumerate(bps_values)]
        ax.bar(positions, subset["positive_anomalies"], width=width, label=regime)
    tick_centers = [position + width * (len(regimes) - 1) / 2 for position in range(len(bps_values))]
    ax.set_xticks(tick_centers)
    ax.set_xticklabels([f"{bps:.0f} bps" for bps in bps_values])
    ax.set(ylabel="Anomalies with positive mean", xlabel="Assumed one-way cost")
    ax.legend(fontsize=8)
    return ax
