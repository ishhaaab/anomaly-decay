"""Generate report figures from a processed panel.

Usage: python scripts/make_figures.py [panel_name]
where panel_name selects data/processed/{panel_name}_panel.csv
(defaults to ``starter``). Outputs land in results/figures/ (gitignored).
"""

import argparse

import pandas as pd

from anomalydecay.costs import cost_sensitivity
from anomalydecay.data import processed_dir, results_dir
from anomalydecay.panel import event_time_summary
from anomalydecay.plots import plot_event_time, plot_half_lives, plot_survival_sensitivity
from anomalydecay.stats import estimate_half_life


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("panel_name", nargs="?", default="starter")
    args = parser.parse_args()
    name = args.panel_name
    figures = results_dir() / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    panel = pd.read_csv(
        processed_dir() / f"{name}_panel.csv",
        parse_dates=["month", "sample_end", "publication_date"],
    )

    event = event_time_summary(panel)
    ax = plot_event_time(event)
    ax.set_title(f"Mean long-short return around publication ({panel['anomaly'].nunique()} anomalies)")
    ax.get_figure().savefig(figures / f"{name}_fig1_event_time.png", dpi=150, bbox_inches="tight")

    half_lives = estimate_half_life(panel)
    ax = plot_half_lives(half_lives)
    ax.get_figure().savefig(figures / f"{name}_fig2_half_lives.png", dpi=150, bbox_inches="tight")

    sensitivity = cost_sensitivity(panel)
    ax = plot_survival_sensitivity(sensitivity)
    ax.set_title("Modelled net-of-cost survival under assumed trading frictions")
    for index, container in enumerate(ax.containers):
        # Stagger vertical label offset per regime so near-equal bar heights
        # don't collide, while keeping labels horizontal.
        ax.bar_label(container, fmt="%d", fontsize=6, padding=1 + index * 2)
    ax.get_figure().savefig(figures / f"{name}_fig3_cost_survival.png", dpi=150, bbox_inches="tight")

    print(f"figures written to {figures} for panel {name!r}")


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()
