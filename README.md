# Anomaly decay: reproducing McLean & Pontiff (2016) on modern data

A research project that reproduces and extends McLean & Pontiff (2016), *Does Academic Research Destroy Stock Return Predictability?* It measures how returns to published equity anomalies decay out-of-sample and after publication, then extends the analysis to 2024.

Most published trading alphas don't survive contact with reality. This project measures how much they decay and why, by reproducing the canonical study on the topic and extending it to the present.

---

## 1. The result to reproduce

McLean & Pontiff took 97 published cross-sectional return predictors and measured each anomaly's long-short return in three windows:

1. In-sample, the original paper's sample period.
2. Post-sample, pre-publication, after the original sample ends but before the paper is published.
3. Post-publication, after the paper comes out.

Their headline findings:

- Returns fall about 26% out-of-sample (post-sample versus in-sample), which they attribute to statistical bias and data-snooping.
- Returns fall about 58% post-publication. The extra decay goes to arbitrageurs trading the anomaly away once it's public, what they call publication-informed trading.
- The gap between the two separates genuine arbitrage decay from statistical bias. Anomalies that are more profitable, more liquid, and cheaper to arbitrage decay faster after publication.

The goal is to reproduce the pattern and report the differences.

## 2. Findings:

On OSAP release `202510` (October 2025, v2.0.0) with 212 published predictors and 173,302 anomaly-months from January 1926 to December 2024:

- Returns fall **29.96%** out of sample and **51.06%** after publication under the McLean-Pontiff estimator; the median anomaly declines **58.8%** post-publication (MP: ~26% and ~58%).
- The out-of-sample decline is robust to calendar-month fixed effects (β = −0.242, t = −4.03), value weighting (57.9% pooled decay), documented-window restriction, and two-way clustering.
- The incremental post-publication decline is not robust to month fixed effects (β = −0.005, t = −0.08), so it reads as suggestive, not established.
- 174 of 212 in-sample means survive Benjamini-Hochberg; 157 of 212 retain a significant FF5 alpha.
- A modelled cost screen: 175 of 212 anomalies have positive gross post-publication means, but only 49 survive 50 bps round trip, 8 survive 100 bps round trip, and 1 survives 200 bps round trip.

## 3. Method overview

**Stage 1: assemble the anomaly panel.** Pull monthly long-short returns for all documented OSAP predictors. For each one record the return series, the original sample window, and the publication year.

**Stage 2: classify regimes per anomaly.** Tag every month as in-sample, post-sample-pre-publication, or post-publication using a January-of-publication-year convention (OSAP documents only the publication year).

**Stage 3: the McLean-Pontiff panel regression.** Pool all anomalies and estimate:

> r_it = α_i + β₁ · PostSample_it + β₂ · PostPublication_it + ε_it

cluster standard errors by calendar month, optionally adding calendar-month fixed effects and two-way (anomaly × month) clustering. Implemented with `linearmodels.PanelOLS`.

**Stage 4: the event-time decay curve.** Re-index every anomaly's return series in event time relative to its publication date and average across anomalies.

**Stage 5: rigor and decomposition.** Multiple-testing (BH) correction, FF5 factor controls, half-life estimation with a significance gate, a transaction-cost survival grid, and a five-axis decomposition of the gap to MP's 58%.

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
    build_panel.py       # starter 22-anomaly panel + pooled regression
    run_scaleup.py       # full 212-anomaly panel + rigor artifacts
    run_rigor.py         # P3/P4 analyses on the starter panel
    run_robustness.py    # variant regressions across OSAP constructions
    diagnose_decay_gap.py# five-axis decomposition of the gap to MP's 58%
    make_figures.py      # regenerate report figures
    selftest_guards.py   # deterministic guard self-tests
  report/            # report_draft.md, research_note.md, audit notes
  results/figures/   # report figures
  README.md
  pyproject.toml
```

## 5. Reproducibility

From the repository root with the virtual-environment interpreter:

```powershell
.\.venv\Scripts\python.exe scripts\build_panel.py
.\.venv\Scripts\python.exe scripts\run_scaleup.py
.\.venv\Scripts\python.exe scripts\run_rigor.py
.\.venv\Scripts\python.exe scripts\run_robustness.py
.\.venv\Scripts\python.exe scripts\make_figures.py full
.\.venv\Scripts\python.exe scripts\diagnose_decay_gap.py
```

Generated data can be found under `data/` and the generated figures under `results/figures/`. Provenance manifests (UTC timestamp, source, row count) accompany every cached file. `scripts/selftest_guards.py` runs 7 deterministic guard tests with no network or cached data.

## 6. Data sources

- [Open Source Asset Pricing](https://www.openassetpricing.com/) (OSAP, Chen & Zimmermann). Pre-computed monthly long-short portfolio returns for 200+ published predictors, each traced to its source paper with sample periods. Primary data source; release `202510` used throughout.
- Kenneth French Data Library. Free, authoritative factor and sorted-portfolio returns, pulled with `pandas_datareader`. Used for the Fama-French five-factor controls (from July 1963).
- JKP Global Factor Data (Jensen, Kelly & Pedersen), *Is There a Replication Crisis in Finance?* (2023) is the natural counterpoint. Downloaded on request; kept local and uncommitted.

## 7. Tech stack

pandas, numpy · `linearmodels` (PanelOLS, clustered SEs) · `statsmodels` (Newey-West, factor regressions) · `pandas_datareader` (French data) · matplotlib/seaborn.

## References

- McLean & Pontiff (2016), *Does Academic Research Destroy Stock Return Predictability?*, J. Finance.
- Chen & Zimmermann (2022), *Open Source Cross-Sectional Asset Pricing*, Critical Finance Review.
- Jensen, Kelly & Pedersen (2023), *Is There a Replication Crisis in Finance?*, J. Finance.
- Fama & French (2015), *A Five-Factor Asset Pricing Model*, J. Financial Economics.
