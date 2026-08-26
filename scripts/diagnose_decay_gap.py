"""Diagnose why the measured post-publication decay differs from McLean-Pontiff's 58%.

Decomposes the gap along five axes, all computable from cached artifacts:
  A. aggregation          : pooled anomaly-month means vs equal-weighted anomaly means
  B. publication-month    : January proxy vs June/December conventions (attenuation test)
  C. composition          : rep-quality subsamples (good-only vs all)
  D. publication era      : pre-1990 vs 1990+ publishers
  E. construction         : op (baseline) vs value-weighted deciles regime means

Reference point: MP report ~26% out-of-sample and ~58% post-publication declines.
"""

import json

import pandas as pd

from anomalydecay.data import (
    download_osap_signal_doc,
    download_osap_variant_ports,
    normalize_long_short_panel,
    processed_dir,
)
from anomalydecay.panel import build_panel, pre_sample_start_mask, select_predictors

REGIMES = ["in_sample", "post_sample_pre_publication", "post_publication"]


def pooled_decay(panel: pd.DataFrame) -> dict:
    means = panel.groupby("regime")["return"].mean()
    base = means["in_sample"]
    return {
        "in_sample_pct": round(base * 100, 4),
        "pspp_decay_pct": round((1 - means["post_sample_pre_publication"] / base) * 100, 2),
        "postpub_decay_pct": round((1 - means["post_publication"] / base) * 100, 2),
        "n_anomalies": int(panel["anomaly"].nunique()),
    }


def anomaly_level_decay(panel: pd.DataFrame) -> dict:
    stats = panel.groupby(["anomaly", "regime"])["return"].agg(["mean", "count"]).unstack("regime")
    complete = stats.dropna()
    pspp_ratio = complete[("mean", "post_sample_pre_publication")] / complete[("mean", "in_sample")] - 1
    post_ratio = complete[("mean", "post_publication")] / complete[("mean", "in_sample")] - 1
    return {
        "anomalies_with_all_regimes": int(len(complete)),
        "pspp_decay_mean_pct": round(pspp_ratio.mean() * 100, 2),
        "pspp_decay_median_pct": round(pspp_ratio.median() * 100, 2),
        "postpub_decay_mean_pct": round(post_ratio.mean() * 100, 2),
        "postpub_decay_median_pct": round(post_ratio.median() * 100, 2),
    }


def main() -> None:
    panel = pd.read_csv(
        processed_dir() / "full_panel.csv",
        parse_dates=["month", "sample_end", "publication_date"],
    )
    metadata = pd.read_csv(processed_dir() / "full_anomaly_metadata.csv")

    results: dict = {"reference": "MP (2016): ~26% out-of-sample, ~58% post-publication"}

    # A. aggregation
    results["A_pooled_months"] = pooled_decay(panel)

    # A0. pre-sample months: share of baseline in-sample months that predate the
    # documented original-paper sample start, and the documented-window-only
    # decay on every estimator.
    pre_mask = pre_sample_start_mask(panel)
    in_sample = panel["regime"].eq("in_sample")
    results["A0_pre_sample_share"] = {
        "in_sample_months": int(in_sample.sum()),
        "predating_months": int((in_sample & pre_mask).sum()),
        "share_pct": round((in_sample & pre_mask).sum() / in_sample.sum() * 100, 2),
    }
    documented = panel.loc[~pre_mask]
    results["A0_documented_window_only"] = {
        "pooled": pooled_decay(documented),
        "mp_style": {
            "pspp_decay_pct": round(
                (1 - documented.groupby(["anomaly", "regime"])["return"].mean()
                 .unstack("regime").dropna()["post_sample_pre_publication"].mean() /
                 documented.groupby(["anomaly", "regime"])["return"].mean()
                 .unstack("regime").dropna()["in_sample"].mean()) * 100, 2),
            "postpub_decay_pct": round(
                (1 - documented.groupby(["anomaly", "regime"])["return"].mean()
                 .unstack("regime").dropna()["post_publication"].mean() /
                 documented.groupby(["anomaly", "regime"])["return"].mean()
                 .unstack("regime").dropna()["in_sample"].mean()) * 100, 2),
        },
        "n_anomalies": int(documented["anomaly"].nunique()),
    }

    results["A_anomaly_equal_weighted"] = anomaly_level_decay(panel)
    means = panel.groupby(["anomaly", "regime"])["return"].mean().unstack("regime").dropna()
    results["A_mp_style_average_of_anomaly_means"] = {
        "pspp_decay_pct": round(
            (1 - means["post_sample_pre_publication"].mean() / means["in_sample"].mean()) * 100, 2
        ),
        "postpub_decay_pct": round(
            (1 - means["post_publication"].mean() / means["in_sample"].mean()) * 100, 2
        ),
        "note": "average per-anomaly regime means first, then ratio — MP's aggregation",
    }

    # B. publication-month convention (rebuild flags with alternative months)
    for month, label in [(1, "B_january_proxy_baseline"), (6, "B_june_convention"), (12, "B_december_convention")]:
        work = panel.copy()
        shifted = work["publication_date"] + pd.offsets.MonthEnd(month - 1)
        work["post_publication"] = work["month"] >= shifted
        work["post_sample"] = work["month"] > work["sample_end"]
        work["regime"] = "in_sample"
        work.loc[work["post_sample"], "regime"] = "post_sample_pre_publication"
        work.loc[work["post_publication"], "regime"] = "post_publication"
        results[label] = pooled_decay(work)

    # C. composition: rep-quality subsamples
    enriched = panel.merge(metadata[["anomaly", "Signal Rep Quality"]], on="anomaly", how="left")
    for label, subset in [
        ("C_good_replication_only", enriched.loc[enriched["Signal Rep Quality"].eq("1_good")]),
        ("C_non_good_replications", enriched.loc[enriched["Signal Rep Quality"].ne("1_good")]),
    ]:
        results[label] = pooled_decay(subset)

    # D. publication era
    era = panel.merge(metadata[["anomaly", "Year"]], on="anomaly", how="left")
    for label, mask in [
        ("D_published_before_1990", era["Year"] < 1990),
        ("D_published_1990_or_later", era["Year"] >= 1990),
    ]:
        results[label] = pooled_decay(era.loc[mask])

    # E. portfolio construction: value-weighted deciles regime means
    docs = download_osap_signal_doc()
    vw_raw = download_osap_variant_ports("deciles_vw")
    predictors = select_predictors(docs, vw_raw)
    vw_panel = build_panel(normalize_long_short_panel(vw_raw, predictors), docs)
    results["E_value_weighted_deciles"] = pooled_decay(vw_panel)

    # F. MP-curated-style cut: top-3 finance journals (optionally <=2012 pubs)
    enriched_journal = panel.merge(
        metadata[["anomaly", "Journal", "Year"]], on="anomaly", how="left"
    )
    top = enriched_journal.loc[enriched_journal["Journal"].isin(["JF", "JFE", "RFS"])]
    results["F_top3_journals_all_years"] = pooled_decay(top)
    results["F_top3_journals_le_2012"] = pooled_decay(top.loc[top["Year"] <= 2012])


    output = processed_dir() / "decay_gap_diagnosis.json"
    output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
