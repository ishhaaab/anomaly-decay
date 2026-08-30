"""Diagnose how the measured decay compares to McLean-Pontiff's ~26% / ~58%.

Decomposes the comparison along seven axes, all computable from cached artifacts:
  A. aggregation          : pooled anomaly-month means, equal-weighted anomaly
                            means (MP-inspired ratio), per-anomaly median (with
                            sign-flip / small-denominator diagnostics), and MP's
                            actual equation-1 in-sample-mean-normalized design
  A0. pre-sample months   : documented-window-only cut
  B. publication-month    : January proxy vs June/December conventions (period-based)
  C. composition          : rep-quality subsamples (good-only vs all)
  D. publication era      : pre-1990 vs 1990+ publishers
  E. construction         : op (baseline) vs value-weighted deciles regime means
  F. journal prestige     : top-3 finance journals
  G. profitability screen : BH in-sample survivors / FF5-alpha survivors only
                            (MP selected anomalies on significant in-sample
                            profitability; the headline conditions on it too)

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


def pooled_decay(panel: pd.DataFrame) -> dict:
    means = panel.groupby("regime")["return"].mean()
    base = means["in_sample"]
    return {
        "in_sample_pct": round(base * 100, 4),
        "pspp_decay_pct": round((1 - means["post_sample_pre_publication"] / base) * 100, 2),
        "postpub_decay_pct": round((1 - means["post_publication"] / base) * 100, 2),
        "n_anomalies": int(panel["anomaly"].nunique()),
    }


def per_anomaly_regime_means(panel: pd.DataFrame) -> pd.DataFrame:
    """Per-anomaly regime means with all three regimes present."""
    return panel.groupby(["anomaly", "regime"])["return"].mean().unstack("regime").dropna()


def mp_style_decay(panel: pd.DataFrame) -> dict:
    """MP-inspired ratio: equal-weighted per-anomaly regime means, then ratio.

    This is NOT MP's own equation-1 design (see ``mp_equation1_decay``); it is
    the closest simple analogue that equal-weights anomalies.
    """
    means = per_anomaly_regime_means(panel)
    return {
        "pspp_decay_pct": round(
            (1 - means["post_sample_pre_publication"].mean() / means["in_sample"].mean()) * 100, 2
        ),
        "postpub_decay_pct": round(
            (1 - means["post_publication"].mean() / means["in_sample"].mean()) * 100, 2
        ),
    }


def anomaly_level_decay(panel: pd.DataFrame) -> dict:
    stats = panel.groupby(["anomaly", "regime"])["return"].agg(["mean", "count"]).unstack("regime")
    complete = stats.dropna()
    pspp_ratio = complete[("mean", "post_sample_pre_publication")] / complete[("mean", "in_sample")] - 1
    post_ratio = complete[("mean", "post_publication")] / complete[("mean", "in_sample")] - 1
    # Sign-flip diagnostic: when the post-publication mean has the opposite sign
    # to the in-sample mean, the ratio mechanically exceeds +100% "decay" (or
    # flips sign entirely), so the raw median is distorted by small-denominator
    # anomalies. Report the median on the sign-consistent subset alongside.
    sign_flip = (
        complete[("mean", "in_sample")] * complete[("mean", "post_publication")]
    ) < 0
    small_base = complete[("mean", "in_sample")].abs() < 0.001
    return {
        "anomalies_with_all_regimes": int(len(complete)),
        "pspp_decay_mean_pct": round(pspp_ratio.mean() * 100, 2),
        "pspp_decay_median_pct": round(pspp_ratio.median() * 100, 2),
        "postpub_decay_mean_pct": round(post_ratio.mean() * 100, 2),
        "postpub_decay_median_pct": round(post_ratio.median() * 100, 2),
        "postpub_sign_flipped_anomalies": int(sign_flip.sum()),
        "postpub_decay_median_sign_consistent_pct": round(post_ratio[~sign_flip].median() * 100, 2),
        "n_sign_consistent": int((~sign_flip).sum()),
        "small_base_anomalies_abs_mean_lt_10bps": int(small_base.sum()),
        "small_base_mean_postpub_ratio_pct": round(post_ratio[small_base].mean() * 100, 2),
    }


def mp_equation1_decay(panel: pd.DataFrame) -> dict:
    """MP's actual Table III design: normalize each anomaly-month return by that
    anomaly's in-sample mean (so the in-sample normalized mean is 1), then
    compare regime means. Requires a positive in-sample mean, so anomalies with
    a non-positive base are excluded and counted.
    """
    means = per_anomaly_regime_means(panel)
    mu = means["in_sample"]
    ok = mu > 0
    normalized = panel.loc[panel["anomaly"].isin(mu.index[ok])].copy()
    normalized["norm"] = normalized["return"] / normalized["anomaly"].map(mu)
    month_weighted = normalized.groupby("regime")["norm"].mean()
    per_anomaly = normalized.groupby(["anomaly", "regime"])["norm"].mean().unstack("regime").dropna()
    return {
        "n_anomalies_positive_base": int(ok.sum()),
        "n_anomalies_excluded_nonpositive_base": int((~ok).sum()),
        "month_weighted": {
            "pspp_decay_pct": round((1 - month_weighted["post_sample_pre_publication"]) * 100, 2),
            "postpub_decay_pct": round((1 - month_weighted["post_publication"]) * 100, 2),
        },
        "anomaly_equal_weighted": {
            "pspp_decay_pct": round(
                (1 - per_anomaly["post_sample_pre_publication"].mean() / per_anomaly["in_sample"].mean()) * 100, 2
            ),
            "postpub_decay_pct": round(
                (1 - per_anomaly["post_publication"].mean() / per_anomaly["in_sample"].mean()) * 100, 2
            ),
        },
        "note": "MP Table III design: r_it / (anomaly i's in-sample mean); in-sample normalized mean = 1",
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
        "mp_inspired": mp_style_decay(documented),
        "n_anomalies": int(documented["anomaly"].nunique()),
    }

    results["A_anomaly_equal_weighted"] = anomaly_level_decay(panel)
    results["A_mp_inspired_average_of_anomaly_means"] = {
        **mp_style_decay(panel),
        "note": "equal-weighted per-anomaly regime means, then ratio — MP-inspired, "
        "not MP's equation-1 normalized-return design",
    }
    results["A_mp_equation1_normalized"] = mp_equation1_decay(panel)

    # B. publication-month convention (rebuild flags with alternative months;
    # period-based boundaries matching classify_regimes)
    for month, label in [(1, "B_january_proxy_baseline"), (6, "B_june_convention"), (12, "B_december_convention")]:
        work = panel.copy()
        shifted = work["publication_date"] + pd.offsets.MonthEnd(month - 1)
        month_period = work["month"].dt.to_period("M")
        work["post_publication"] = month_period >= shifted.dt.to_period("M")
        work["post_sample"] = month_period > work["sample_end"].dt.to_period("M")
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

    # G. profitability-screened samples: MP selected anomalies on statistically
    # significant in-sample profitability; the headline decay conditions on the
    # same screens here (BH-corrected in-sample mean tests, FF5-alpha BH).
    tests = pd.read_csv(processed_dir() / "full_multiple_testing.csv")
    alphas = pd.read_csv(processed_dir() / "full_factor_alphas.csv")
    for label, names in [
        ("G_bh_insample_survivors", tests.loc[tests["reject_bh"].eq(True), "anomaly"]),
        ("G_ff5_alpha_survivors", alphas.loc[alphas["alpha_reject_bh_ff5"].eq(True), "anomaly"]),
    ]:
        sub = panel.loc[panel["anomaly"].isin(names)]
        results[label] = {**pooled_decay(sub), "mp_inspired": mp_style_decay(sub)}

    output = processed_dir() / "decay_gap_diagnosis.json"
    output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
