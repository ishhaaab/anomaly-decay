"""Bootstrap seed-stability sweep for the half-life identification gate.

The pipeline gate already requires the percentile criterion to hold under a
seed ensemble (seeds 0, 1, 2). This script shifts the whole ensemble window
(seeds s, s+1, s+2 for s = 0..4) and asserts the identified set does not move.
Pre-empts "did you cherry-pick a seed?". Writes
``half_life_seed_stability.json`` with the per-window identified sets, a
stability flag, and the worst-case margin to the zero boundary.

Exit code 1 if the identified set is not stable across windows.

Run: .venv\\Scripts\\python.exe scripts\\bootstrap_seed_stability.py
"""

import json

import pandas as pd

from anomalydecay.data import processed_dir
from anomalydecay.stats import estimate_half_life

WINDOWS = [(0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5), (4, 5, 6)]


def main() -> None:
    panel = pd.read_csv(
        processed_dir() / "full_panel.csv",
        parse_dates=["month", "sample_end", "publication_date"],
    )
    per_window: dict[str, list[str]] = {}
    q975_by_anomaly: dict[str, list[float]] = {}
    for window in WINDOWS:
        result = estimate_half_life(panel, bootstrap_seeds=window)
        identified = result.loc[result["fit_status"].eq("identified"), "anomaly"].tolist()
        per_window[str(window)] = sorted(identified)
        for _, row in result.loc[result["bootstrap_q975"].notna()].iterrows():
            q975_by_anomaly.setdefault(row["anomaly"], []).append(float(row["bootstrap_q975"]))
        print(f"seeds {window}: {len(identified)} identified")

    reference = per_window[str(WINDOWS[0])]
    stable = all(per_window[str(w)] == reference for w in WINDOWS[1:])

    # worst-case margin: how close the least-negative ensemble q975 comes to 0
    margins = {
        anomaly: -max(ts) for anomaly, ts in q975_by_anomaly.items() if anomaly in reference
    }
    output = {
        "seed_windows": [list(w) for w in WINDOWS],
        "identified_set_reference": reference,
        "per_window": per_window,
        "stable": bool(stable),
        "min_margin_note": "margin = distance of the worst (largest) ensemble bootstrap q97.5 "
                           "below zero, in the decay rate's own units; reported per identified "
                           "anomaly via min over windows",
        "worst_q975_by_anomaly": {k: round(v, 6) for k, v in sorted(margins.items())},
    }
    out_path = processed_dir() / "half_life_seed_stability.json"
    out_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))
    if not stable:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
