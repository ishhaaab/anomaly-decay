"""Deterministic guard self-tests — no network, no cached data required.

Run:  .\\.venv\\Scripts\\python.exe scripts\\selftest_guards.py
Each test mirrors an adversarial case from the second-pass review. Exit code
is non-zero if any assertion fails.
"""

import numpy as np
import pandas as pd

from anomalydecay.regressions import factor_alpha_table, fit_mp_regression
from anomalydecay.stats import anomaly_mean_tests, estimate_half_life


def make_panel(anomalies=("A", "B"), months=36, seed=7):
    rng = np.random.default_rng(seed)
    frames = []
    dates = pd.date_range("2000-01-31", periods=months, freq="ME")
    for name in anomalies:
        frames.append(
            pd.DataFrame(
                {
                    "anomaly": name,
                    "month": dates,
                    "return": rng.normal(0.005, 0.02, months),
                    "post_sample": True,
                    "post_publication": True,
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


def test_single_anomaly_regression_raises():
    panel = make_panel(anomalies=("A",))
    try:
        fit_mp_regression(panel)
    except ValueError:
        return "PASS"
    raise AssertionError("single-anomaly input did not raise")


def test_duplicate_rows_raise_even_with_nan_return():
    panel = make_panel()
    dup = panel.iloc[[0]].copy()
    dup["return"] = np.nan
    poisoned = pd.concat([panel, dup], ignore_index=True)
    assert poisoned.duplicated(subset=["anomaly", "month"]).sum() == 1
    try:
        fit_mp_regression(poisoned)
    except ValueError:
        return "PASS"
    raise AssertionError("duplicate row with NaN return did not raise")


def make_factors(months, constant=False, with_nan=False):
    rng = np.random.default_rng(11)
    index = pd.date_range("2000-01-31", periods=months, freq="ME").to_period("M")
    values = rng.normal(0.0, 0.01, (months, 5))
    if constant:
        values[:, 0] = 0.01
    frame = pd.DataFrame(values, index=index, columns=["Mkt-RF", "SMB", "HML", "RMW", "CMA"])
    if with_nan:
        frame.iloc[5, 1] = np.nan
    return frame


def alpha_panel(months=30):
    rng = np.random.default_rng(3)
    dates = pd.date_range("2000-01-31", periods=months, freq="ME")
    return pd.DataFrame({"anomaly": "X", "month": dates, "return": rng.normal(0.004, 0.02, months)})


def test_constant_factor_returns_rank_deficient():
    out = factor_alpha_table(alpha_panel(), make_factors(30, constant=True), min_observations=10)
    status = out["fit_status"].iloc[0]
    assert status == "rank_deficient", f"expected rank_deficient, got {status}"
    assert pd.isna(out["alpha_pct_per_month"].iloc[0])
    return "PASS"


def test_nan_factor_does_not_crash():
    out = factor_alpha_table(alpha_panel(), make_factors(30, with_nan=True), min_observations=10)
    row = out.iloc[0]
    assert row["fit_status"] == "ok" and row["n"] == 29, f"expected clean drop to n=29, got {row.to_dict()}"
    return "PASS"


def test_short_sample_flagged():
    out = factor_alpha_table(alpha_panel(months=6), make_factors(6), min_observations=24)
    assert out["fit_status"].iloc[0] == "insufficient_observations"
    return "PASS"


def test_half_life_degenerate_input_status():
    # Constant returns: the exponential mean-decay fit has no variation to
    # estimate, so it must be flagged as degenerate, never assigned a half-life.
    months = 24
    panel = pd.DataFrame(
        {
            "anomaly": "Z",
            "month": pd.date_range("2010-02-28", periods=months, freq="ME"),
            "return": [0.01] * months,
            "post_publication": True,
            "event_month": list(range(months)),
        }
    )
    out = estimate_half_life(panel)
    assert out["fit_status"].iloc[0] in {"degenerate_input", "fit_failed"}, out.to_dict()
    assert pd.isna(out["half_life_months"].iloc[0])
    return "PASS"


def test_half_life_extrapolation_flag():
    # Slow decay over a short window: the fitted half-life must exceed the
    # observed post-publication span and be flagged extrapolated, never drawn
    # as a fully-anchored measurement.
    months = 24
    event = np.arange(months, dtype=float)
    rng = np.random.default_rng(5)
    # Slow decay (HL ~173 months) over a 23-month window with tight noise, so
    # the decay is statistically significant yet its half-life exceeds the
    # observed span -> must be flagged extrapolated.
    returns = 0.05 * np.exp(-0.004 * event) + rng.normal(0, 0.0015, months)
    panel = pd.DataFrame(
        {
            "anomaly": "R",
            "month": pd.date_range("2010-02-28", periods=months, freq="ME"),
            "return": returns,
            "post_publication": True,
            "event_month": event,
        }
    )
    out = estimate_half_life(panel)
    row = out.iloc[0]
    assert row["fit_status"] == "identified", row.to_dict()
    assert bool(row["extrapolated"]), row.to_dict()
    assert row["half_life_months"] > row["observed_span_months"], row.to_dict()
    return "PASS"


def test_half_life_bootstrap_gate_contract():
    # The identification gate requires the asymptotic HAC t-statistic, a
    # negative 97.5th percentile of the bootstrap decay distribution, and a
    # half-life above the 12-month measurement floor. Lock the contract: an
    # identified row always carries a finite bootstrap q97.5 below zero and a
    # half-life at or above the floor; the bootstrap is deterministic.
    months = 60
    event = np.arange(months, dtype=float)
    rng = np.random.default_rng(13)
    returns = 0.03 * np.exp(-0.03 * event) + rng.normal(0, 0.004, months)
    panel = pd.DataFrame(
        {
            "anomaly": "G",
            "month": pd.date_range("2010-02-28", periods=months, freq="ME"),
            "return": returns,
            "post_publication": True,
            "event_month": event,
        }
    )
    out = estimate_half_life(panel)
    row = out.iloc[0]
    if row["fit_status"] == "identified":
        assert np.isfinite(row["bootstrap_q975"]) and row["bootstrap_q975"] < 0, row.to_dict()
        assert row["half_life_months"] >= 12.0, row.to_dict()
    else:
        # Either an identification check failed or the bootstrap refused; in
        # every case no half-life may appear.
        assert pd.isna(out["half_life_months"].iloc[0]), row.to_dict()
    again = estimate_half_life(panel)
    assert again["bootstrap_q975"].iloc[0] == row["bootstrap_q975"], "bootstrap not deterministic"
    return "PASS"


def test_half_life_weak_decay_blocked_by_bootstrap():
    # Moderate decay in wide noise: the asymptotic HAC t clears -1.96 but the
    # bootstrap spread of the decay rate is wide enough that resampling
    # inference does not confirm identification. The dual gate must refuse the
    # half-life (this is the step/outlier failure mode the asymptotic gate
    # alone let through on real data).
    months = 40
    event = np.arange(months, dtype=float)
    rng = np.random.default_rng(2)
    returns = 0.02 * np.exp(-0.02 * event) + rng.normal(0, 0.02, months)
    panel = pd.DataFrame(
        {
            "anomaly": "W",
            "month": pd.date_range("2010-02-28", periods=months, freq="ME"),
            "return": returns,
            "post_publication": True,
            "event_month": event,
        }
    )
    out = estimate_half_life(panel)
    row = out.iloc[0]
    assert pd.isna(row["half_life_months"]), row.to_dict()
    assert row["fit_status"] == "not_identified", row.to_dict()
    return "PASS"


def test_half_life_synthetic_recovery():
    # Ground truth: plant r_t = a*exp(b*t) + eps with known b and require the
    # pipeline to recover it — the fitted decay rate must land within 3 HAC
    # standard errors of truth and the half-life within 15% of ln(2)/(-b).
    months = 120
    event = np.arange(months, dtype=float)
    b_true = -0.02
    rng = np.random.default_rng(4)
    returns = 0.03 * np.exp(b_true * event) + rng.normal(0, 0.004, months)
    panel = pd.DataFrame(
        {
            "anomaly": "S",
            "month": pd.date_range("2010-01-31", periods=months, freq="ME"),
            "return": returns,
            "post_publication": True,
            "event_month": event,
        }
    )
    row = estimate_half_life(panel).iloc[0]
    assert row["fit_status"] == "identified", row.to_dict()
    se = abs(row["decay_rate"] / row["decay_rate_tstat"])
    assert abs(row["decay_rate"] - b_true) < 3 * se, row.to_dict()
    hl_true = np.log(2) / (-b_true)
    assert abs(row["half_life_months"] - hl_true) / hl_true < 0.15, row.to_dict()
    return "PASS"


def test_half_life_step_shift_refused():
    # Ground truth for the tang pathology: a one-time level shift (elevated
    # mean for months 0-11, zero-mean noise after) that the exponential model
    # fits as statistically significant fast decay. The asymptotic HAC gate
    # passes; the bootstrap gate must refuse the half-life.
    months = 96
    event = np.arange(months, dtype=float)
    rng = np.random.default_rng(2)
    returns = np.where(event < 12, 0.026, 0.0) + rng.normal(0, 0.02, months)
    panel = pd.DataFrame(
        {
            "anomaly": "X",
            "month": pd.date_range("2010-01-31", periods=months, freq="ME"),
            "return": returns,
            "post_publication": True,
            "event_month": event,
        }
    )
    row = estimate_half_life(panel).iloc[0]
    assert row["decay_rate_tstat"] <= -1.96, (
        f"step shift should pass the asymptotic gate for this test to bind: {row.to_dict()}"
    )
    # A step fits as implausibly fast decay (implied half-life below the
    # 12-month measurement floor), so the gate refuses it no matter what the
    # resampling interval says: monthly data cannot measure that fast a decay.
    implied_hl = np.log(2) / abs(row["decay_rate"])
    assert implied_hl < 12.0, row.to_dict()
    assert row["fit_status"] == "not_identified" and pd.isna(row["half_life_months"]), row.to_dict()
    return "PASS"


def test_mean_test_degenerate_input():
    months = 24
    panel = pd.DataFrame(
        {
            "anomaly": "C",
            "month": pd.date_range("2010-02-28", periods=months, freq="ME"),
            "return": [0.003] * months,
            "regime": "in_sample",
        }
    )
    out = anomaly_mean_tests(panel)
    assert out["fit_status"].iloc[0] == "degenerate_input", out.to_dict()
    return "PASS"


def main() -> None:
    tests = [
        test_single_anomaly_regression_raises,
        test_duplicate_rows_raise_even_with_nan_return,
        test_constant_factor_returns_rank_deficient,
        test_nan_factor_does_not_crash,
        test_short_sample_flagged,
        test_half_life_degenerate_input_status,
        test_half_life_extrapolation_flag,
        test_half_life_bootstrap_gate_contract,
        test_half_life_weak_decay_blocked_by_bootstrap,
        test_half_life_synthetic_recovery,
        test_half_life_step_shift_refused,
        test_mean_test_degenerate_input,
    ]
    results = {test.__name__: test() for test in tests}
    for name, verdict in results.items():
        print(f"{verdict}: {name}")
    print(f"{len(results)}/{len(results)} guard tests passed")


if __name__ == "__main__":
    main()
