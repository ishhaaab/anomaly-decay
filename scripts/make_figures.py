"""Generate the three report figures from the processed starter panel.

Outputs land in results/figures/ (gitignored, regenerable). Run after
scripts/build_panel.py.
"""

import pandas as pd

from anomalydecay.costs import cost_sensitivity
from anomalydecay.data import processed_dir, results_dir
from anomalydecay.panel import event_time_summary
from anomalydecay.plots import plot_event_time, plot_half_lives, plot_survival_sensitivity
from anomalydecay.stats import estimate_half_life


def main() -> None:
    figures = results_dir() / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    panel = pd.read_csv(
        processed_dir() / "starter_panel.csv",
        parse_dates=["month", "sample_end", "publication_date"],
    )

    event = event_time_summary(panel)
    ax = plot_event_time(event)
    ax.get_figure().savefig(figures / "fig1_event_time.png", dpi=150, bbox_inches="tight")

    half_lives = estimate_half_life(panel)
    ax = plot_half_lives(half_lives)
    ax.get_figure().savefig(figures / "fig2_half_lives.png", dpi=150, bbox_inches="tight")

    sensitivity = cost_sensitivity(panel)
    ax = plot_survival_sensitivity(sensitivity)
    ax.set_title("Modelled net-of-cost survival under assumed trading frictions")
    ax.get_figure().savefig(figures / "fig3_cost_survival.png", dpi=150, bbox_inches="tight")

    print(f"figures written to {figures}")


if __name__ == "__main__":
    main()
