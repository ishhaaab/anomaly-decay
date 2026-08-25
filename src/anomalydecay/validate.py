"""Phase 0 validation command for one OSAP anomaly."""

from __future__ import annotations

import argparse
import json

from .data import download_osap_portfolio, download_osap_signal_doc, normalize_long_short, processed_dir
from .panel import classify_regimes


def run(predictor: str = "BM", force: bool = False) -> dict:
    docs = download_osap_signal_doc(force=force)
    match = docs.loc[docs["Acronym"].eq(predictor)]
    if match.empty:
        raise ValueError(f"Predictor {predictor!r} is not present in OSAP signal documentation")
    metadata = match.iloc[0]
    raw = download_osap_portfolio(predictor, force=force)
    returns = normalize_long_short(raw, predictor)
    panel = classify_regimes(
        returns,
        sample_end_year=int(metadata["SampleEndYear"]),
        publication_year=int(metadata["Year"]),
    )
    output = processed_dir() / f"{predictor.lower()}_phase0_panel.csv"
    panel.to_csv(output, index=False)
    summary = {
        "predictor": predictor,
        "source_release": "OSAP October 2025 / v2.0.0",
        "source_paper": metadata["Authors"],
        "sample_start_year": int(metadata["SampleStartYear"]),
        "sample_end_year": int(metadata["SampleEndYear"]),
        "publication_year": int(metadata["Year"]),
        "publication_month_convention": "January of documented publication year",
        "observations": int(len(panel)),
        "in_sample_observations": int(panel["regime"].eq("in_sample").sum()),
        "in_sample_mean_return_decimal": float(panel.loc[panel["regime"].eq("in_sample"), "return"].mean()),
        "in_sample_mean_return_percent": float(panel.loc[panel["regime"].eq("in_sample"), "return"].mean() * 100),
        "output": str(output),
    }
    (output.with_suffix(".json")).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictor", default="BM")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.predictor, args.force), indent=2))


if __name__ == "__main__":
    main()
