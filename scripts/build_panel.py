"""Build the P1 starter panel and run the P2 pooled regression."""

import json

from anomalydecay.data import download_osap_portfolios, download_osap_signal_doc, normalize_long_short_panel, processed_dir
from anomalydecay.panel import STARTER_PREDICTORS, build_panel, event_time_summary
from anomalydecay.regressions import fit_mp_regression


def main() -> None:
    docs = download_osap_signal_doc()
    available = set(docs["Acronym"])
    selected = [name for name in STARTER_PREDICTORS if name in available]
    raw = download_osap_portfolios()
    returns = normalize_long_short_panel(raw, selected)
    panel = build_panel(returns, docs)
    panel_path = processed_dir() / "starter_panel.csv"
    event_path = processed_dir() / "starter_event_time.csv"
    panel.to_csv(panel_path, index=False)
    event_time_summary(panel).to_csv(event_path, index=False)
    result = fit_mp_regression(panel)
    summary = {
        "selected_predictors": selected,
        "requested_predictors": STARTER_PREDICTORS,
        "anomalies": int(panel["anomaly"].nunique()),
        "observations": int(len(panel)),
        "date_min": str(panel["month"].min().date()),
        "date_max": str(panel["month"].max().date()),
        "coefficients": {key: float(value) for key, value in result.params.items()},
        "tstats": {key: float(value) for key, value in result.tstats.items()},
        "panel": str(panel_path),
        "event_time": str(event_path),
    }
    (processed_dir() / "starter_panel_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
