# Does Academic Research Still Destroy Stock Return Predictability? Evidence from 212 Anomalies, 1926–2024

*Draft research note. Status: results complete, writing in progress. All numbers trace to committed scripts and `data/processed/` artifacts. OSAP release `202510` (October 2025, v2.0.0) throughout.*

## Abstract

I reproduce the core of McLean and Pontiff (2016) on modern open data: 212 published cross-sectional predictors from the Open Source Asset Pricing project, 173,302 anomaly-months from January 1926 through December 2024. Using MP-faithful aggregation, anomaly returns fall **29.96%** out-of-sample (MP: ~26%) and **51.06%** post-publication (MP: ~58%); the median anomaly declines **58.8%** post-publication — numerically close to MP's ~58% despite different samples, constructions, and date conventions. The residual gap concentrates in three places: estimator choice, microcap-heavy equal weighting (value-weighted deciles show 57.9% pooled decay), and sample composition — only 13 of 212 anomalies predate 1990, and those classics decay at MP-like rates (55–60%) while post-1990 publications decay less (~41%), a split consistent with — though not proof of — MP's arbitrage-capital interpretation. A modelled cost screen shows the economic edge is fragile: 175 of 212 anomalies have positive gross means post-publication, but only **8 retain positive modelled net means at 50 bps one-way (100 bps round-trip) costs, and a single one at 100 bps one-way (200 bps round-trip)**. All statements here are about declines following publication in observational data; no causal identification is claimed.

## 1. Introduction

McLean and Pontiff (2016) asked whether academic publication destroys return predictability, separating statistical bias (out-of-sample shrinkage) from arbitrage (the additional decline after publication). They documented ~26% out-of-sample decline and ~58% after publication across 97 anomalies ending around their publication cycles in top journals.

This note rebuilds that exercise on open, replication-verified data extending twelve years past MP's sample, then asks what survived into the modern factor-investing era. It is a reproduction of a *pattern*, not an estimate-by-estimate match — different data, different predictor set, different vintage (per the project spec).

## 2. Data

- **Predictor returns**: OSAP October 2025 release (`202510`), original-paper ("op") long-short monthly portfolios for all **212 predictors** with LS series and complete documentation; 173,302 anomaly-months, 1926-01 → 2024-12. Returns converted from percentage points to decimals at a single normalization point.
- **Dates per predictor**: original-paper sample start/end years and publication year from OSAP's signal documentation (zero missing; zero violations of publication-after-sample-end). Publication *month* is not documented; the convention is January of the publication year, month-end. Measured sensitivity to this convention is under one percentage point (Section 5).
- **Factor controls**: Ken French Fama-French 5-factor monthly returns (1963-07 onward, which bounds alpha windows).
- **Robustness constructions**: OSAP equal-/value-weighted deciles and two liquidity screens.
- Provenance manifests (UTC timestamps, download method, row counts) accompany every cached file; raw data are regenerable and uncommitted.

## 3. Method

Each anomaly-month is assigned to a regime:

- **In-sample** — on or before December of the documented sample-end year;
- **Post-sample, pre-publication** — after sample end, before the publication-month proxy;
- **Post-publication** — on or after it.

Decay is reported under three aggregations (they answer different questions; none is hidden):

1. **Month-pooled**: mean return per regime over all anomaly-months.
2. **MP-style**: average each anomaly's mean within regime, then ratio — MP's own aggregation.
3. **Median anomaly**: per-anomaly ratio median, robust to small-denominator skew.

The pooled panel regression is

r_it = α + β₁·PostSample_it + β₂·PostPublication_it + anomaly FE + ε_it,

estimated by `linearmodels.PanelOLS` with standard errors clustered by calendar month.

## 4. Main results

**Regime means (month-pooled, all 212):**

| Regime | Mean %/mo | vs in-sample |
|---|---:|---:|
| In-sample | 0.581 | — |
| Post-sample, pre-pub | 0.436 | −24.9% |
| Post-publication | 0.336 | −42.3% |

**Aggregation matters, and we report all of it:**

| Estimator | Out-of-sample | Post-publication |
|---|---:|---:|
| Month-pooled | 24.9% | 42.3% |
| **MP-style (headline)** | **30.0%** | **51.1%** |
| Median anomaly | 26.2% | 58.8% |

*Figure 1*: event-time curve, mean LS return by months-since-publication (−60…+60), ≥209 anomalies contributing at every event month (`full_fig1_event_time.png`).

**Pooled regression (212 anomalies):** β₁ = −0.139%/mo (t = −1.86); β₂ = −0.134%/mo (t = −1.78). Both marginally significant; consistent in sign with the raw means but attenuated because fixed effects absorb level differences and the two dummies split overlapping tails.

**Alternative specifications** (robustness required by audit): adding calendar-month fixed effects *strengthens* the post-sample decline (β₁ = −0.242%/mo, t = −4.03) but eliminates the incremental post-publication effect (β₂ = −0.005%/mo, t = −0.08) — once common macro shocks are absorbed, little publication-specific decline remains in this 212-anomaly panel. Two-way (anomaly × month) clustering leaves baseline inference essentially unchanged (t = −1.76 / −1.64). The publication-increment should therefore be read as suggestive, not established; the out-of-sample shrinkage itself is the robust component across specifications.

## 5. Why the post-publication number sits below MP's 58%:

(`decay_gap_diagnosis.json`; every row reproducible via `diagnose_decay_gap.py`)

| Cut | OOS decay | Post-pub decay | n |
|---|---:|---:|---:|
| Full panel, month-pooled | 24.9% | 42.3% | 212 |
| Full panel, MP-style | 30.0% | **51.1%** | 212 |
| Median anomaly | 26.2% | **58.8%** | 212 |
| Value-weighted deciles | 32.8% | **57.9%** | 179 |
| Published before 1990 | 59.7% | **55.5%** | 13 |
| Published 1990+ | 22.6% | 40.7% | 199 |
| Documented windows only (drop pre-sample months) | — | pooled 34.9%; MP-style 37.4% / **56.3%** | 212 |
| Top-3 journals (JF/JFE/RFS) ≤2012 | 20.1% | 37.4% | 119 |
| Good replications only | 25.0% | 42.9% | 158 |
| December (vs January) convention | 26.2% | 42.8% | 212 |

Reading:

0. **Pre-sample months**: OSAP replications often begin before the source paper's window; 33.2% of baseline "in-sample" months predate it. Restricting to documented windows raises decay on every estimator — the baseline headline is conservative.
1. **Estimator**: MP-style aggregation recovers most of the gap (51.1%); the median anomaly matches MP outright (58.8%). Month-pooled weighting overweights long-history anomalies and is *not* MP's method.
2. **Construction**: value-weighted deciles hit 57.9% — equal-weighted originals load on microcaps where measured decay compresses.
3. **Era composition (observational, hypothesis only)**: our 13 pre-1990 classics decay at MP rates; the 199 modern publications decay less. This is *consistent with* MP's arbitrage-capital story — post-1995, systematic capital was often already deployed when papers landed — but this analysis measures no arbitrage capital directly; era proxies also absorb compositional, data-quality, and macro-regime differences, so the mechanism is not identified. The journal-prestige cut does *not* recover MP's magnitude (37–38%), so prestige filtering alone isn't the story either.
4. **Ruled out**: the January publication proxy (<1pp), and replication-quality mix (good-only ≈ full sample).

## 6. Rigor layer

**Multiple testing.** Of 212 in-sample mean tests, **174 survive Benjamini-Hochberg at 5%** — the in-sample effects are broadly real, which makes the out-of-sample shrinkage interpretable as decay rather than discovery failure. After FF5 controls (Newey-West SEs), **157/212** anomalies retain significant intercepts over their available history. That rejects zero conditional alpha under this particular five-factor specification; it is a level statement and does not establish independence from omitted factors, nonlinear exposures, or mining.

**Modelled net-of-cost survival under assumed trading frictions** *(not actual investor returns; constant proportional costs applied monthly)*:

| One-way cost | Round-trip | Gross-positive post-pub anomalies |
|---:|---:|---:|
| 0 bps | 0 bps | 175 / 212 |
| 25 bps | 50 bps | 49 / 212 |
| 50 bps | 100 bps | **8 / 212** |
| 100 bps | 200 bps | **1 / 212** |

The quotable result: even before demanding statistical significance, roughly **96% of post-publication anomaly returns would not clear 100 bps round-trip costs**.

**Half-lives.** The mean long-short return is fit to an exponential decay of the *level* — E[r_t] = a·exp(b·t), b < 0 — by nonlinear least squares on post-publication months (≥24 observations), with the decay rate's standard error Newey–West HAC robust to serial correlation and heteroskedasticity (a design change from an earlier draft that regressed log|r|, which measured shrinkage of absolute-return magnitude rather than the mean). A half-life is reported only when a > 0, b < 0, **and the HAC t-statistic ≤ −1.96** — decay statistically distinguishable from zero; each estimate is also flagged as *extrapolated* if its half-life exceeds the observed post-publication span (a projection past the data rather than a measured decay). Under that gate only **10 of 212** anomalies qualify, ranging from 4 months (tang) to 31 years (DivYieldST ≈ 373 months), dominated by short-horizon reversal/announcement signals whose post-publication mean visibly collapses. None of the ten currently trips the extrapolation flag — the collapse in the mean is fast enough to be observed within each anomaly's own window — but the guard stays in the pipeline so any future estimate past the data is drawn and labelled as a projection, not a measured decay. Reported as a diagnostic with explicit caveats rather than a headline distribution; the honest conclusion is that per-anomaly exponential decay of the mean is *rarely and imprecisely identified* in monthly long-short data. *Figure 2* shows the ten (`full_fig2_half_lives.png`). *Figure 3* shows the survival grid with value labels (`full_fig3_cost_survival.png`).

**Portfolio construction.** Re-running the pooled regression across five OSAP constructions: in the 22-anomaly starter slice the baseline post-sample t-statistic is −2.11 and loses significance under value-weighted deciles and liquidity screens; after scaling to all 212 anomalies the full-panel baseline is t = −1.86, and both coefficients hover just below conventional significance across variants (the incremental publication coefficient turns more negative under microcap/price exclusion, up to t = −2.57). Pattern-level, not estimate-level, agreement with MP.

## 7. Extensions 

1. **Secondary — half-life distribution**: implemented; but with weak identification weak (see above).
2. **Primary — net-of-cost survival**: implemented; headline table above.
3. **Optional — JKP international comparison**: not started; using (CC BY-NC 4.0) with retrieval code published.

## 8. Limitations

- **Association, not causation**: "post-publication decay" describes a decline following publication in observational data. There is no untreated control group, no exogenous variation in publication timing, and the incremental publication effect does not survive calendar-month fixed effects (Section 4). MP-style language ("publication destroys predictability") is inherited framing, not an identified mechanism.
- **Published-only selection**: anomalies enter the sample by having been published; nothing here measures unpublished failures. MP share this constraint.
- **Replication data**: OSAP portfolios are careful replications, not CRSP-native reconstructions; construction differences versus original papers (and versus MP's own implementations) move levels.
- **Date proxy**: publication month is a convention; its measured impact is <1pp but exact-date robustness remains open.
- **In-sample window breadth**: the baseline keeps 33.2% of months that predate the documented sample start (OSAP replications begin early). The documented-window-only cut raises decay on every estimator (Section 5), so this choice makes the headline conservative rather than flattering — but the regime label "in-sample" should be read as "pre-publication baseline."
- **Unconditional regime means pool heterogeneous windows**; the fixed-effects regression is the disciplined estimate, and it lands marginally significant, so headline language stays at "pattern reproduced," never point-match claimed.
- **Cost model is proportional and turnover-blind**; borrow fees, capacity, and impact are absent, so survival counts are optimistic *and* pessimistic in different directions. "Survive" always means "positive modelled mean net return," never realized investor profitability.

## 9. Reproducibility and attribution

```powershell
.\.venv\Scripts\python.exe scripts\build_panel.py      # starter panel
.\.venv\Scripts\python.exe scripts\run_scaleup.py     # full 212-anomaly panel + rigor
.\.venv\Scripts\python.exe scripts\run_robustness.py  # variant regressions
.\.venv\Scripts\python.exe scripts\make_figures.py full
```

Data: Open Source Asset Pricing (Chen & Zimmermann), openassetpricing.com cites Chen & Zimmermann (2022). Factors: Kenneth French Data Library. Design basis: McLean & Pontiff (2016). No raw third-party data is redistributed by this repository.
