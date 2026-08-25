"""Run the pooled MP regression across OSAP portfolio variants.

Each variant re-uses the same anomaly list and metadata; only the portfolio
construction differs. Results answer: does the gross-return pattern survive
alternative weightings (deciles EW/VW) and liquidity screens (excluding
microcaps or low-price stocks)? This is a within-OSAP comparison, so all
variants share the same release vintage and publication-year proxy.
"""

import json

import pandas as pd

from anomalydecay.data import (
    download_osap_signal_doc,
    download_osap_variant_ports,
    normalize_long_short_panel,
    processed_dir,
)
from anomalydecay.panel import STARTER_PREDICTORS, build_panel
from anomalydecay.regressions import fit_mp_regression

VARIANTS = ["op", "deciles_ew", "deciles_vw", "ex_nyse_p20_me", "ex_price5"]

VARIANT_LABELS = {
    "op": "original-paper portfolios (baseline)",
    "deciles_ew": "10-decile sorts, equal-weighted",
    "deciles_vw": "10-decile sorts, value-weighted",
    "ex_nyse_p20_me": "liquidity screen: ME above 20th NYSE percentile",
    "ex_price5": "liquidity screen: price above $5",
}


def main() -> None:
    docs = download_osap_signal_doc()
    available = set(docs["Acronym"])
    selected = [name for name in STARTER_PREDICTORS if name in available]
    rows = []
    for variant in VARIANTS:
        raw = download_osap_variant_ports(variant)
        returns = normalize_long_short_panel(raw, selected)
        panel = build_panel(returns, docs)
        result = fit_mp_regression(panel)
        rows.append(
            {
                "variant": variant,
                "description": VARIANT_LABELS[variant],
                "anomalies": int(panel["anomaly"].nunique()),
                "observations": int(len(panel)),
                "post_sample_coef": float(result.params["post_sample"]),
                "post_sample_tstat": float(result.tstats["post_sample"]),
                "post_publication_coef": float(result.params["post_publication"]),
                "post_publication_tstat": float(result.tstats["post_publication"]),
            }
        )
        print(f"done: {variant}")
    table = pd.DataFrame(rows)
    table.to_csv(processed_dir() / "starter_robustness_variants.csv", index=False)
    summary = {
        "variants": VARIANTS,
        "note": (
            "Same 22-anomaly starter set and OSAP 202510 release across variants; "
            "publication month is the January-of-year proxy throughout."
        ),
        "output": "starter_robustness_variants.csv",
    }
    (processed_dir() / "starter_robustness_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
