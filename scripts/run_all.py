"""One-command verification: pipeline -> guard self-tests -> artifact-consistency
tests -> docx build -> document-freshness linter.

Makes "pipeline re-run end-to-end" executable instead of aspirational. Each
step must exit zero or the chain stops with that step's exit code.

Usage:
    .venv\\Scripts\\python.exe scripts\\run_all.py                # full chain
    .venv\\Scripts\\python.exe scripts\\run_all.py --skip-pipeline  # cached-artifact verify
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PIPELINE = [
    "scripts/build_panel.py",
    "scripts/run_rigor.py",
    "scripts/run_robustness.py",
    "scripts/run_scaleup.py",
    "scripts/diagnose_decay_gap.py",
]


def run_step(name: str, args: list[str]) -> None:
    print(f"\n=== {name} ===", flush=True)
    result = subprocess.run(
        [sys.executable, "-X", "utf8", *args],
        cwd=ROOT,
    )
    if result.returncode != 0:
        print(f"\nrun_all: FAILED at step {name!r} (exit {result.returncode})")
        sys.exit(result.returncode)
    print(f"=== {name}: OK ===")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-pipeline", action="store_true",
                        help="reuse the existing data/processed artifacts")
    parser.add_argument("--skip-docx", action="store_true",
                        help="skip the docx rebuild (e.g. document open in Word)")
    options = parser.parse_args()

    if not options.skip_pipeline:
        for script in PIPELINE:
            run_step(f"pipeline: {script}", [script])
    else:
        print("skipping pipeline (cached artifacts)")

    run_step("guard self-tests", ["scripts/selftest_guards.py"])
    run_step("artifact-consistency tests", ["-m", "pytest", "tests/", "-q"])
    if not options.skip_docx:
        run_step("docx build", ["build_report_docx.py"])
    run_step("document-freshness linter", ["scripts/check_docs.py"])

    print("\nrun_all: ALL STEPS PASSED")


if __name__ == "__main__":
    main()
