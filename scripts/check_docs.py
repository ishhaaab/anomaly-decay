"""Document-freshness linter.

Fails (exit 1) when the derived documents lag the artifacts they quote, when
the docx carries stale-content canaries, or when the environment would strand
a docx build. The failure mode this guards: the docx builder ran, the final
file swap silently failed, and everything downstream looked fine.

Checks:
  1. no stranded build output (_build_output.docx) and no Word lock file
     (~$*.docx) in the repo root — a lock means a build will fail to swap;
  2. every derived document is newer than the newest artifact it quotes
     (data/processed/*, results/figures/*);
  3. the appended report inside project-desc.docx contains the current
     headline canaries and none of the known-stale ones (scanned only after
     the appended-report title, so the assignment spec's own example text is
     exempt).

Run: .venv\\Scripts\\python.exe scripts\\check_docs.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DERIVED_DOCS = [
    "report/research_note.md",
    "report/report_draft.md",
    "README.md",
    "project-desc.docx",
]
# Artifacts whose values the derived docs quote. The full-panel artifacts and
# figures carry every reported number; the seed-stability JSON backs the
# half-life gate claim. (Provenance-only artifacts such as
# bm_upstream_validation.json are not quoted and are excluded, or every
# auxiliary run would force document touches.)
ARTIFACT_GLOBS = [
    "data/processed/full_*.csv",
    "data/processed/full_*.json",
    "data/processed/half_life_seed_stability.json",
    "results/figures/full_*.png",
]

# Strings the current report must contain (paragraph text, pre-encoding).
REQUIRED_CANARIES = [
    "47.3",                       # sign-consistent median (the fixed headline)
    "50 / 212",                   # current survival count at the 50 bps round-trip cap
    "sign-consistent",            # the median caveat exists
    "tangency-portfolio",         # tang described correctly
    "Robustness and decomposition",  # standalone robustness section
    "5 of the 14",                # precise bootstrap/floor refusal count
    "three-seed ensemble",        # seed-robust half-life gate
    "unstable (\u221217% to +2%)",  # eq-1 out-of-sample instability disclosure (Table 3 note)
]
# Strings that indicate a stale report (never legitimate in the appended report).
FORBIDDEN_CANARIES = [
    "29.96", "51.06", "51.1%", "24.9%", "42.3%", "42.9%", "42.8%",
    "10 of 212", "9/212",
    "MP-style (headline)", "matches McLean and Pontiff",
    "short-horizon liquidity signal", "roughly half",
    "every robustness check", "bracket MP's ~26%",
    "\u22120.139", "-0.139", "0.436",
]

REPORT_TITLE = "Does Academic Research Still Destroy Stock Return Predictability"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def artifact_newest_mtime() -> float:
    mtimes = [os.path.getmtime(p) for pattern in ARTIFACT_GLOBS for p in ROOT.glob(pattern)]
    if not mtimes:
        return 0.0
    return max(mtimes)


def docx_report_text(path: Path) -> str:
    """Concatenated text of everything after the appended-report title:
    paragraphs and table cells (the spec section before the title is exempt)."""
    import zipfile

    from docx import Document

    doc = Document(str(path))
    start = None
    for i, p in enumerate(doc.paragraphs):
        if p.text.startswith(REPORT_TITLE):
            start = i
            break
    if start is None:
        return ""
    chunks = [p.text for p in doc.paragraphs[start:]]
    # table cells: only tables positioned after the title's XML element
    title_element = doc.paragraphs[start]._p
    seen_title = False
    for child in doc.element.body:
        if child is title_element:
            seen_title = True
        if seen_title and child.tag == f"{{{W_NS}}}tbl":
            for node in child.findall(f".//{{{W_NS}}}t"):
                chunks.append(node.text or "")
    return "\n".join(chunks)


def main() -> int:
    failures: list[str] = []
    warnings: list[str] = []

    # 1. stranded build output / Word lock
    if (ROOT / "_build_output.docx").exists():
        failures.append("_build_output.docx exists — the previous docx build never swapped; "
                        "close Word (if open) and re-run build_report_docx.py")
    locks = [p.name for p in ROOT.glob("~$*.docx")]
    if locks:
        failures.append(f"Word lock file(s) present: {locks} — close the document before building")

    # 2. freshness
    # The docx is generated from artifacts, so staleness is a hard failure.
    # The markdown docs are hand-edited; a pipeline re-run always bumps
    # artifact mtimes, so a stale markdown doc is a warning to re-review and
    # touch, not an automatic failure (numeric drift is covered by the golden
    # tests regardless).
    newest_artifact = artifact_newest_mtime()
    for rel in DERIVED_DOCS:
        path = ROOT / rel
        if not path.exists():
            failures.append(f"derived document missing: {rel}")
            continue
        doc_mtime = os.path.getmtime(path)
        if newest_artifact and doc_mtime < newest_artifact:
            message = (
                f"{rel} is older than the newest artifact — regenerate/re-review the document"
            )
            if rel.endswith(".docx"):
                failures.append(message)
            else:
                warnings.append(message)

    # 3. docx canaries
    docx_path = ROOT / "project-desc.docx"
    if docx_path.exists():
        text = docx_report_text(docx_path)
        if not text:
            failures.append("project-desc.docx contains no appended report")
        else:
            for canary in REQUIRED_CANARIES:
                if canary not in text:
                    failures.append(f"docx canary MISSING (stale report?): {canary!r}")
            for canary in FORBIDDEN_CANARIES:
                if canary in text:
                    failures.append(f"docx canary STALE-VALUE PRESENT: {canary!r}")
            # Table 7 must not list tang as an identified half-life
            if "\ntang\n" in text or text.startswith("tang\n"):
                failures.append("docx lists 'tang' as a standalone half-life row")
    else:
        failures.append("project-desc.docx missing")

    if warnings:
        print("check_docs: warnings")
        for w in warnings:
            print(f"  ! {w}")
    if failures:
        print("check_docs: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("check_docs: PASS (freshness, canaries, no stranded builds)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
