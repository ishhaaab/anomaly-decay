"""Determinism check: re-run the artifact-generating pipeline from cache and
assert every artifact is byte-identical.

The report quotes numbers to two decimals; a dependency bump or a stray
non-determinism (unseeded RNG, dict ordering, timestamp leakage) must not be
able to change them silently. Run this after upgrading any dependency.

Writes nothing to the repo; exits 1 with the list of changed files on any
mismatch.

Run: .venv\\Scripts\\python.exe scripts\\check_determinism.py
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "results" / "figures"

PIPELINE = [
    ["scripts/build_panel.py"],
    ["scripts/run_rigor.py"],
    ["scripts/run_robustness.py"],
    ["scripts/run_scaleup.py"],
    ["scripts/diagnose_decay_gap.py"],
    ["scripts/make_figures.py"],      # starter figures
    ["scripts/make_figures.py", "full"],  # report figures
]


def snapshot() -> dict[str, str]:
    hashes: dict[str, str] = {}
    for folder in (PROCESSED, FIGURES):
        for path in sorted(folder.glob("*")):
            if path.is_file():
                hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def run(script_args: list[str]) -> None:
    print(f"  re-running {script_args}")
    result = subprocess.run([sys.executable, "-X", "utf8", *script_args], cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"check_determinism: pipeline step {script_args!r} failed (exit {result.returncode})")


def main() -> None:
    print("snapshot 1 (current artifacts)")
    before = snapshot()
    print("re-running the pipeline from cache")
    for script in PIPELINE:
        run(script)
    print("snapshot 2 (after re-run)")
    after = snapshot()

    changed = sorted(
        (name, before.get(name), after.get(name))
        for name in set(before) | set(after)
        if before.get(name) != after.get(name)
    )
    if changed:
        print("check_determinism: FAIL — artifacts changed across identical runs:")
        for name, old, new in changed:
            print(f"  - {name}: {str(old)[:12]} -> {str(new)[:12]}")
        sys.exit(1)
    print(f"check_determinism: PASS ({len(after)} artifacts byte-identical across runs)")


if __name__ == "__main__":
    main()
