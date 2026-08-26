"""Scale the analysis from the 22-anomaly starter set to all documented OSAP predictors.

Runs off cached release-wide downloads (no network needed unless the cache is
missing). Produces full_* counterparts of every starter artifact: panel, event
time, pooled regression summary, multiple-testing table, cost sensitivity,
half-lives, FF5 alphas, and the five-variant robustness regression.
"""

import json

import pandas as pd

from anomalydecay.costs import cost_sensitivity
from anomalydecay.data import (
    download_osap_signal_doc,
    download_osap_variant_ports,
    ensure_french_factors,
    normalize_long_short_panel,
    processed_dir,
)
from anomalydecay.panel import build_panel, drop_thin_in_sample, event_time_summary, select_predictors
from anomalydecay.regressions import factor_alpha_table, fit_mp_regression
from anomalydecay.stats import anomaly_mean_tests, benjamini_hochberg, estimate_half_life

VARIANTS = ["op", "deciles_ew", "deciles_vw", "ex_nyse_p20_me", "ex_price5"]
MIN_INSAMPLE_OBS = 24


def main() -> None:
    docs = download_osap_signal_doc()
    raw_op = download_osap_variant_ports("op")
    predictors = select_predictors(docs, raw_op)
    print(f"predictors available in both documentation and op portfolios: {len(predictors)}")

    returns = normalize_long_short_panel(raw_op, predictors)
    panel = build_panel(returns, docs)
    panel, dropped = drop_thin_in_sample(panel, MIN_INSAMPLE_OBS)
    if dropped:
        print(f"dropped for < {MIN_INSAMPLE_OBS} in-sample months: {dropped}")
    kept = sorted(panel["anomaly"].unique())
    panel.to_csv(processed_dir() / "full_panel.csv", index=False)
    event_time_summary(panel).to_csv(processed_dir() / "full_event_time.csv", index=False)

    result = fit_mp_regression(panel)
    result_month_fe = fit_mp_regression(panel, time_effects=True)
    result_two_way = fit_mp_regression(panel, two_way_cluster=True)
    metadata_columns = [
        "Acronym", "Authors", "Year", "SampleStartYear", "SampleEndYear",
        "Journal", "Cat.Economic", "Signal Rep Quality", "Predictability in OP",
        "GScholarCites202509",
    ]
    metadata = docs.loc[docs["Acronym"].isin(kept), metadata_columns].rename(
        columns={"Acronym": "anomaly"}
    )
    metadata.to_csv(processed_dir() / "full_anomaly_metadata.csv", index=False)

    tests = anomaly_mean_tests(panel)
    tests.to_csv(processed_dir() / "full_multiple_testing.csv", index=False)
    sensitivity = cost_sensitivity(panel)
    sensitivity.to_csv(processed_dir() / "full_cost_sensitivity.csv", index=False)
    half_lives = estimate_half_life(panel)
    half_lives.to_csv(processed_dir() / "full_half_lives.csv", index=False)
    factors = ensure_french_factors()
    alphas = factor_alpha_table(panel, factors)
    adjusted = benjamini_hochberg(alphas["alpha_pvalue"]).drop(columns="pvalue")
    alphas = alphas.join(adjusted).rename(
        columns={"pvalue_bh": "alpha_pvalue_bh", "reject_bh": "alpha_reject_bh_ff5"}
    )
    alphas.to_csv(processed_dir() / "full_factor_alphas.csv", index=False)

    variant_rows = []
    for variant in VARIANTS:
        raw = download_osap_variant_ports(variant)
        variant_returns = normalize_long_short_panel(raw, predictors)
        variant_panel = build_panel(variant_returns, docs)
        variant_panel, _ = drop_thin_in_sample(variant_panel, MIN_INSAMPLE_OBS)
        fit = fit_mp_regression(variant_panel)
        variant_rows.append(
            {
                "variant": variant,
                "anomalies": int(variant_panel["anomaly"].nunique()),
                "observations": int(len(variant_panel)),
                "post_sample_coef": float(fit.params["post_sample"]),
                "post_sample_tstat": float(fit.tstats["post_sample"]),
                "post_publication_coef": float(fit.params["post_publication"]),
                "post_publication_tstat": float(fit.tstats["post_publication"]),
            }
        )
        print(f"variant done: {variant}")
    pd.DataFrame(variant_rows).to_csv(
        processed_dir() / "full_robustness_variants.csv", index=False
    )

    summary = {
        "predictors_available": len(predictors),
        "anomalies_kept": len(kept),
        "dropped_thin_in_sample": dropped,
        "min_in_sample_obs_rule": MIN_INSAMPLE_OBS,
        "observations": int(len(panel)),
        "date_min": str(panel["month"].min().date()),
        "date_max": str(panel["month"].max().date()),
        "coefficients": {k: float(v) for k, v in result.params.items()},
        "tstats": {k: float(v) for k, v in result.tstats.items()},
        "month_fe_coefficients": {k: float(v) for k, v in result_month_fe.params.items()},
        "month_fe_tstats": {k: float(v) for k, v in result_month_fe.tstats.items()},
        "two_way_cluster_coefficients": {k: float(v) for k, v in result_two_way.params.items()},
        "two_way_cluster_tstats": {k: float(v) for k, v in result_two_way.tstats.items()},
        "half_life_estimable": int(half_lives["half_life_months"].notna().sum()),
        "factor_alphas_surviving_bh_5pct": int(alphas["alpha_reject_bh_ff5"].sum()),
        "rep_quality_counts": docs.loc[docs["Acronym"].isin(kept), "Signal Rep Quality"]
        .value_counts(dropna=False)
        .to_dict(),
        "outputs": [
            "full_panel.csv",
            "full_event_time.csv",
            "full_anomaly_metadata.csv",
            "full_multiple_testing.csv",
            "full_cost_sensitivity.csv",
            "full_half_lives.csv",
            "full_factor_alphas.csv",
            "full_robustness_variants.csv",
        ],
    }
    (processed_dir() / "full_panel_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
