"""Upstream data validation: does OSAP's BM series behave like the public
benchmark it claims to replicate?

Every pipeline check is conditional on OSAP's returns being right — this is
the one check that tests the data source itself. It rebuilds the book-to-market
long-short spread from Ken French's 6 value-weight portfolios (2x3 size x B/M;
the standard HML construction: (SV + BV)/2 - (SG + BG)/2) and correlates it
with OSAP's BM long-short series over (a) the full overlap and (b) BM's
documented original-paper sample window. Strong correlation and a shared
window support "the inputs are the data they claim to be"; a collapse would
flag an OSAP construction or vintage problem upstream of this pipeline.

Writes ``bm_upstream_validation.json`` and exits 1 when the documented-window
correlation falls below 0.5.

Run: .venv\\Scripts\\python.exe scripts\\validate_bm_upstream.py
"""

import json

import pandas as pd

from anomalydecay.data import (
    download_osap_signal_doc,
    download_osap_variant_ports,
    normalize_long_short_panel,
    processed_dir,
)

CORRELATION_FLOOR = 0.5


def french_hml() -> pd.DataFrame:
    """Monthly value-weighted HML spread from the French 6 portfolios 2x3."""
    from pandas_datareader import data as web

    frame = web.DataReader("6_Portfolios_2x3", "famafrench", start=pd.Timestamp("1926-07-01"))
    table = frame[0]  # average value-weighted returns -- monthly
    if not isinstance(table.index, pd.PeriodIndex):
        table.index = pd.to_datetime(table.index.astype(str)).to_period("M")
    table = table.apply(pd.to_numeric, errors="coerce") / 100.0
    cols = {c.lower().strip(): c for c in table.columns}
    small_value = table[cols["small hibm"]]
    big_value = table[cols["big hibm"]]
    small_growth = table[cols["small lobm"]]
    big_growth = table[cols["big lobm"]]
    return ((small_value + big_value) / 2 - (small_growth + big_growth) / 2).rename("hml_6vw")


def main() -> None:
    docs = download_osap_signal_doc()
    raw = download_osap_variant_ports("op")
    osap_bm = normalize_long_short_panel(raw, ["BM"])
    osap_series = osap_bm.set_index(osap_bm["month"].dt.to_period("M"))["return"].rename("osap_bm_ls")

    documented_start = int(docs.loc[docs["Acronym"].eq("BM"), "SampleStartYear"].iloc[0])

    hml = french_hml()
    merged = pd.concat([osap_series, hml], axis=1).dropna()

    corr_full = float(merged["osap_bm_ls"].corr(merged["hml_6vw"]))
    documented = merged.loc[merged.index >= pd.Period(f"{documented_start}-01")]
    corr_documented = float(documented["osap_bm_ls"].corr(documented["hml_6vw"]))

    output = {
        "osap_series": "BM long-short, OSAP op portfolios (release 202510)",
        "benchmark": "Ken French 6 value-weight portfolios 2x3: (SV+BV)/2 - (SG+BG)/2",
        "documented_sample_start_year": documented_start,
        "overlap_months_full": int(len(merged)),
        "overlap_window_full": f"{merged.index.min()} .. {merged.index.max()}",
        "overlap_months_documented_window": int(len(documented)),
        "correlation_full_overlap": round(corr_full, 4),
        "correlation_documented_window": round(corr_documented, 4),
        "correlation_floor": CORRELATION_FLOOR,
        "pass": bool(corr_documented >= CORRELATION_FLOOR),
    }
    out_path = processed_dir() / "bm_upstream_validation.json"
    out_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))
    if not output["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
