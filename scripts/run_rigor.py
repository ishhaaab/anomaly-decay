"""Run the default P3/P4 analyses on the generated starter panel."""

import json

import pandas as pd

from anomalydecay.costs import cost_sensitivity
from anomalydecay.data import ensure_french_factors, processed_dir
from anomalydecay.regressions import factor_alpha_table
from anomalydecay.stats import anomaly_mean_tests, benjamini_hochberg, estimate_half_life


def main() -> None:
    path = processed_dir() / "starter_panel.csv"
    panel = pd.read_csv(path, parse_dates=["month", "sample_end", "publication_date"])
    tests = anomaly_mean_tests(panel)
    tests.to_csv(processed_dir() / "starter_multiple_testing.csv", index=False)
    sensitivity = cost_sensitivity(panel)
    sensitivity.to_csv(processed_dir() / "starter_cost_sensitivity.csv", index=False)
    half_lives = estimate_half_life(panel)
    half_lives.to_csv(processed_dir() / "starter_half_lives.csv", index=False)
    factors = ensure_french_factors()
    alphas = factor_alpha_table(panel, factors)
    adjusted = benjamini_hochberg(alphas["alpha_pvalue"]).drop(columns="pvalue")
    alphas = alphas.join(adjusted).rename(
        columns={"pvalue_bh": "alpha_pvalue_bh", "reject_bh": "alpha_reject_bh_ff5"}
    )
    alphas.to_csv(processed_dir() / "starter_factor_alphas.csv", index=False)
    summary = {
        "cost_grid": "0, 2.5, 5, 7.5, 10, 12.5, 15, 20, 25, 50, 100 one-way bps; round-trip is twice one-way",
        "multiple_testing_rows": len(tests),
        "half_life_estimable": int(half_lives["half_life_months"].notna().sum()),
        "factor_alpha_window": "FF5 availability starts 1963-07; pre-1963 months excluded per anomaly",
        "factor_alphas_rows": len(alphas),
        "factor_alphas_surviving_bh_5pct": int(alphas["alpha_reject_bh_ff5"].sum()),
        "outputs": [
            "starter_multiple_testing.csv",
            "starter_cost_sensitivity.csv",
            "starter_half_lives.csv",
            "starter_factor_alphas.csv",
        ],
    }
    (processed_dir() / "rigor_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
