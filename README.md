# Anomaly decay: reproducing McLean & Pontiff (2016) on modern data

This project reproduces and extends McLean & Pontiff (2016), *Does Academic Research Destroy Stock Return Predictability?* Most published trading alphas don't survive the real world. The study measures how much they decay and why, then carries the analysis forward to 2024.

---

## 1. The result to reproduce

McLean & Pontiff took 97 published cross-sectional return predictors and measured each anomaly's long-short return in three windows:

1. In-sample: the original paper's sample period.
2. Post-sample, pre-publication: after the original sample ends, before the paper is published.
3. Post-publication: after the paper appears.

Their headline findings:

- Returns fall about 26% out of sample (post-sample versus in-sample). They put that down to statistical bias and data-snooping.
- Returns fall about 58% post-publication. The extra decay comes from arbitrageurs trading the anomaly away once it's public, which they call publication-informed trading.
- The gap between the two separates genuine arbitrage decay from statistical bias. Anomalies that are more profitable, more liquid, and cheaper to arbitrage decay faster after publication.

The goal is to reproduce the pattern and report where this project differs.

## 2. Findings

On OSAP release `202510` (October 2025, v2.0.0), with 212 published predictors and 173,302 anomaly-months from January 1926 to December 2024:

- Returns fall 26–32% out of sample under the ratio estimators. The normalized design's own out-of-sample comparison is unstable, −17% to +2%, because it divides by near-zero in-sample means. After publication the fall is 40–51% across all four estimators: month-pooled 26.0%/42.1%, equal-weighted anomaly-mean 32.1%/50.7%, MP's own normalized-return design 40.5%/51.3%. That lines up directionally with MP's ~26% and ~58%, but the post-publication magnitude sits below MP's under every defensible estimator. The raw per-anomaly median (58.8%) is inflated by 35 sign-flipped anomalies; the sign-consistent median is 47.3%.
- The out-of-sample decline survives calendar-month fixed effects (β = −0.245, t = −4.08), two-way clustering, and the documented-window restriction. Under value weighting and liquidity screens the sign survives but significance fades.
- The publication-specific increment can't be told apart from zero under month fixed effects (t ≈ 0). Because publication years are compressed (1973–2016, median 2006), month fixed effects can't separate a small publication effect from none in this panel.
- 174 of 212 in-sample means survive Benjamini-Hochberg; 157 of 212 keep a significant FF5 alpha.
- Half-lives: 9 of 212 anomalies show a post-publication mean decay that passes the asymptotic (HAC) test, a seed-ensemble percentile-bootstrap check, and a 12-month measurement floor, with half-lives from 24 to 373 months.
- A modelled cost screen: 175 of 212 anomalies have a positive gross post-publication mean, but only 50 survive a 50 bps round trip, 9 survive 100 bps, and 1 survives 200 bps. Read these as upper bounds for equal-weighted, microcap-loaded portfolios.

## 3. Method overview

**Stage 1: assemble the anomaly panel.** Pull monthly long-short returns for all documented OSAP predictors. For each one record the return series, the original sample window, and the publication year.

**Stage 2: classify regimes per anomaly.** Tag every month as in-sample, post-sample-pre-publication, or post-publication using a January-of-publication-year convention (OSAP documents only the publication year).

**Stage 3: the McLean-Pontiff panel regression.** Pool all anomalies and estimate:

> r_it = α_i + β₁ · PostSample_it + β₂ · PostPublication_it + ε_it

cluster standard errors by calendar month, optionally adding calendar-month fixed effects and two-way (anomaly × month) clustering. Implemented with `linearmodels.PanelOLS`.

**Stage 4: the event-time decay curve.** Re-index every anomaly's return series in event time relative to its publication date and average across anomalies.

**Stage 5: rigor and decomposition.** Multiple-testing (BH) correction, FF5 factor controls, half-life estimation under a three-part identification gate (asymptotic test, seed-ensemble percentile bootstrap, 12-month measurement floor), a transaction-cost survival grid, and a seven-axis decomposition of the gap to MP's 58%.

## 4. Repo structure

```
anomaly-decay/
  data/
    raw/             # downloaded OSAP / French files
    processed/       # cleaned panel + derived tables
  src/anomalydecay/
    __init__.py
    data.py          # pull + cache OSAP / French, normalize returns
    panel.py         # assemble anomaly panel, regime classification
    regressions.py   # PanelOLS spec, per-anomaly alpha
    stats.py         # multiple-testing, half-lives
    costs.py         # transaction-cost overlay
    plots.py         # event-time curve, half-life, survival grids
    validate.py      # validation entry point
  scripts/
    build_panel.py              # starter 22-anomaly panel + pooled regression
    run_scaleup.py              # full 212-anomaly panel + rigor artifacts
    run_rigor.py                # P3/P4 analyses on the starter panel
    run_robustness.py           # variant regressions across OSAP constructions
    diagnose_decay_gap.py       # seven-axis decomposition of the gap to MP's 58%
    make_figures.py             # regenerate report figures
    selftest_guards.py          # deterministic guard self-tests
    run_all.py                  # one-command verification chain
    check_docs.py               # document-freshness linter
    check_determinism.py        # byte-identical artifact re-run check
    bootstrap_seed_stability.py # half-life gate vs bootstrap seed windows
    validate_bm_upstream.py     # OSAP BM vs Ken French HML rebuild
  tests/
    test_artifact_consistency.py # golden-number regression tests
  report/            # report_draft.md, research_note.md, audit notes
  results/figures/   # report figures
  README.md
  pyproject.toml
  requirements-lock.txt
```

## 5. Reproducibility

From the repository root with the virtual-environment interpreter:

```powershell
.\.venv\Scripts\python.exe scripts\build_panel.py
.\.venv\Scripts\python.exe scripts\run_scaleup.py
.\.venv\Scripts\python.exe scripts\run_rigor.py
.\.venv\Scripts\python.exe scripts\run_robustness.py
.\.venv\Scripts\python.exe scripts\diagnose_decay_gap.py
.\.venv\Scripts\python.exe scripts\make_figures.py full
.\.venv\Scripts\python.exe scripts\selftest_guards.py
```

Generated data lives under `data/` and the figures under `results/figures/`. Provenance manifests (UTC timestamp, source, row count) accompany every cached file.

Verification tooling:

- `scripts/run_all.py` runs the whole chain in one command: pipeline, guard self-tests, artifact-consistency tests, docx build, freshness linter. Pass `--skip-pipeline` to reuse cached artifacts.
- `tests/test_artifact_consistency.py` recomputes every headline from the panel and asserts it against the summary artifacts and the report's constants. Each sentinel corresponds to a bug this project actually shipped at some point. It also replicates the PanelOLS regression in statsmodels and requires β agreement to 1e-6.
- `scripts/selftest_guards.py` runs 12 deterministic adversarial tests of the input guards and identification gates, including synthetic ground-truth recovery and step-shift refusal for the half-life estimator.
- `scripts/check_docs.py` lints document freshness. Derived documents must be newer than the artifacts they quote, the docx must carry the current headline canaries, and a stranded build output or Word lock file fails the check.
- `scripts/bootstrap_seed_stability.py` verifies the half-life identification set does not depend on the bootstrap draw. Result lands in `data/processed/half_life_seed_stability.json`.
- `scripts/validate_bm_upstream.py` checks the data source itself, correlating OSAP's BM series against a Ken French 6-portfolio HML rebuild. Result lands in `data/processed/bm_upstream_validation.json`.
- `scripts/check_determinism.py` re-runs the pipeline and asserts byte-identical artifacts. Run it after any dependency upgrade. Exact versions are frozen in `requirements-lock.txt`.

## 6. Data sources

- [Open Source Asset Pricing](https://www.openassetpricing.com/) (OSAP, Chen & Zimmermann). Pre-computed monthly long-short portfolio returns for 200+ published predictors, each traced to its source paper with sample periods. Primary data source; release `202510` used throughout.
- Kenneth French Data Library. Free, authoritative factor and sorted-portfolio returns, pulled with `pandas_datareader`. Used for the Fama-French five-factor controls (from July 1963).
- JKP Global Factor Data (Jensen, Kelly & Pedersen), *Is There a Replication Crisis in Finance?* (2023) is the natural counterpoint. Downloaded on request; kept local and uncommitted.

## 7. Tech stack

pandas, numpy · `linearmodels` (PanelOLS, clustered SEs) · `statsmodels` (Newey-West, factor regressions) · `pandas_datareader` (French data) · matplotlib.

## References

- McLean & Pontiff (2016), *Does Academic Research Destroy Stock Return Predictability?*, J. Finance.
- Chen & Zimmermann (2022), *Open Source Cross-Sectional Asset Pricing*, Critical Finance Review.
- Jensen, Kelly & Pedersen (2023), *Is There a Replication Crisis in Finance?*, J. Finance.
- Fama & French (2015), *A Five-Factor Asset Pricing Model*, J. Financial Economics.
