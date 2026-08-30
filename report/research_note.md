# Does Academic Research Still Destroy Stock Return Predictability? Evidence from 212 Anomalies, 1926-2024

*Draft research note. Status: results complete, writing in progress. All numbers trace to committed scripts and `data/processed/` artifacts. OSAP release `202510` (October 2025, v2.0.0) throughout. Regime boundaries are calendar-period based. Half-life identification requires the asymptotic test, a seed-ensemble percentile bootstrap, and a 12-month measurement floor. Decay is reported under four estimators rather than one.*

## Abstract

I reproduce the core of McLean and Pontiff (2016) on modern open data: 212 published cross-sectional predictors from the Open Source Asset Pricing project, 173,302 anomaly-months from January 1926 through December 2024. Anomaly returns fall 26-32% out of sample under the ratio estimators and 40-51% after publication across all four estimators (month-pooled 26.0%/42.1%; equal-weighted anomaly-mean 32.1%/50.7%; MP's own in-sample-mean-normalized design 40.5%/51.3%). That lines up directionally with MP's ~26% and ~58%, but the post-publication magnitude sits below MP's under every defensible estimator. The normalized design's out-of-sample comparison is unstable, -17% to +2%, because it divides by near-zero in-sample means. The frequently quoted per-anomaly median (58.8%) overstates the match: 35 of 212 anomalies flip return sign after publication, which mechanically inflates their decline ratios. BetaFP is the clean example, +0.03%/mo in-sample versus -0.35%/mo after publication, reading as a "1453% decline." Among the 177 sign-consistent anomalies the median decline is 47.3%. The shortfall versus MP concentrates in sample composition: only 13 of 212 anomalies predate 1990, and those decay at MP-like rates (55-62%) while post-1990 publications decay less (~40%). That split is consistent with, though not proof of, MP's arbitrage-capital interpretation. A modelled cost screen shows the economic edge is fragile: 175 of 212 anomalies have positive gross means after publication, but only 9 stay positive at 50 bps one-way (100 bps round-trip) costs, and a single one at 100 bps one-way (200 bps round-trip). Every statement here is about a decline that follows publication in observational data; no causal identification is claimed.

## 1. Introduction

McLean and Pontiff (2016) asked whether academic publication destroys return predictability. They separated statistical bias, the out-of-sample shrinkage, from arbitrage, the additional decline after publication. Across 97 anomalies ending around their publication cycles in top journals, they documented a ~26% out-of-sample decline and ~58% after publication.

This note rebuilds that exercise on open, replication-verified data extending twelve years past MP's sample, then asks what survived into the modern factor-investing era. It is a reproduction of a pattern, not an estimate-by-estimate match. Different data, different predictor set, different vintage. Because the headline magnitude depends on the aggregation estimator, all four defensible estimators are reported and the comparison to MP is made at the level of the range they span.

## 2. Data

- Predictor returns: OSAP October 2025 release (`202510`), original-paper ("op") long-short monthly portfolios for all 212 predictors with a long-short series and complete documentation; 173,302 anomaly-months, 1926-01 to 2024-12. Returns converted from percentage points to decimals at a single normalization point.
- Dates per predictor: original-paper sample start/end years and publication year from OSAP's signal documentation (zero missing; zero violations of publication-after-sample-end). Publication *month* is not documented; the convention is January of the publication year, month-end. Measured sensitivity to this convention is about one percentage point (Section 5).
- Factor controls: Ken French Fama-French 5-factor monthly returns (1963-07 onward, which bounds alpha windows).
- Robustness constructions: OSAP equal-/value-weighted deciles and two liquidity screens.
- Provenance manifests (UTC timestamps, download method, row counts) accompany every cached file; raw data are regenerable and uncommitted.

## 3. Method

Each anomaly-month is assigned to a regime. Boundaries are compared as calendar *periods*, not raw timestamps. OSAP month labels are last-trading-day dates (for example, 1998-01-30), so a timestamp comparison against a month-end boundary would misclassify the publication month itself for 46 of 212 anomalies:

- In-sample: calendar month on or before December of the documented sample-end year.
- Post-sample, pre-publication: after sample end, before the publication-month proxy.
- Post-publication: calendar month on or after the publication-month proxy.

Decay is reported under four aggregations. They answer different questions, and none is hidden:

1. Month-pooled: mean return per regime over all anomaly-months. Weights long-history anomalies heavily.
2. Equal-weighted anomaly-mean ratio (MP-inspired): average each anomaly's mean within regime, then ratio. Equal-weights anomalies but is not MP's own design.
3. Median anomaly: median of per-anomaly decline ratios. Robust to skew, but mechanically distorted when an anomaly's post-publication mean flips sign relative to its in-sample mean (ratio magnitudes then exceed 100% arbitrarily); the sign-consistent median is reported alongside.
4. MP equation-1 normalized: normalize each anomaly-month return by that anomaly's in-sample mean (in-sample normalized mean equals 1), then compare regime means. This is MP's actual Table III design. It requires a positive in-sample base (2 of 212 anomalies excluded) and is highly sensitive to near-zero bases, which is why it is reported but not used as the headline.

The pooled panel regression is

r_it = a + b1·PostSample_it + b2·PostPublication_it + anomaly FE + e_it,

estimated by `linearmodels.PanelOLS` with standard errors clustered by calendar month.

## 4. Main results

Regime means, month-pooled, all 212:

| Regime | Mean %/mo | vs in-sample |
|---|---|---:|
| In-sample | 0.581 | - |
| Post-sample, pre-pub | 0.430 | -26.0% |
| Post-publication | 0.337 | -42.1% |

Aggregation matters, and all of it is reported:

| Estimator | Out-of-sample | Post-publication |
|---|---|---:|
| Month-pooled | 26.0% | 42.1% |
| Equal-weighted anomaly-mean (MP-inspired) | 32.1% | 50.7% |
| Median anomaly (all 212) | 26.2% | 58.8% |
| Median anomaly, sign-consistent only (n=177) | - | 47.3% |
| MP equation-1 normalized (n=210) | 1.5% | 40.5% |

MP's ~26% out-of-sample sits inside the range the four estimators span (-17% to +32%) rather than at its edge. The normalized design's out-of-sample endpoints are unstable by construction, because its normalization divides by near-zero in-sample means (Section 5). Every estimator falls short of MP's ~58% post-publication. The raw median's apparent match to 58% is an artifact of the 35 sign-flipped anomalies noted above, so it is not treated as a reproduction of MP's estimate. *Figure 1* shows the event-time curve, mean long-short return by months-since-publication (-60 to +60), with at least 209 anomalies contributing at every event month (`full_fig1_event_time.png`).

Pooled regression (212 anomalies): b1 = -0.145%/mo (t = -1.94); b2 = -0.127%/mo (t = -1.67). Both sit just below conventional significance, consistent in sign with the raw means but attenuated because fixed effects absorb level differences and the two dummies split overlapping tails.

Alternative specifications: adding calendar-month fixed effects strengthens the post-sample decline (b1 = -0.245%/mo, t = -4.08) but removes the incremental post-publication effect (b2 approximately 0, t = +0.01). Two-way (anomaly x month) clustering leaves baseline inference essentially unchanged (t = -1.84 / -1.55). One caveat on reading the month-FE result as "no publication effect": publication years in this panel are compressed into 1973-2016 (median 2006), 144 of 624 calendar months have over 90% of active anomalies already post-publication, and the 13 pre-1990 publications contribute only 12.8% of post-publication anomaly-months. Under month FE, b2 is identified only from a thin cross-sectional wedge. The correct reading is that month FE cannot distinguish a publication-specific effect here, not that the effect is absent. MP's own month-FE specification retained a large publication decline in their sample. The publication-increment should therefore be read as suggestive and unidentified under this design; the out-of-sample shrinkage is the robust component across specifications.

## 5. Why the post-publication number sits below MP's 58%

(`decay_gap_diagnosis.json`; every row reproducible via `diagnose_decay_gap.py`)

| Cut | OOS decay | Post-pub decay | n |
|---|---|---:|---:|
| Full panel, month-pooled | 26.0% | 42.1% | 212 |
| Full panel, MP-inspired | 32.1% | 50.7% | 212 |
| Median anomaly (all) | 26.2% | 58.8% | 212 |
| Median anomaly, sign-consistent | - | 47.3% | 177 |
| MP equation-1 normalized, month-weighted | 1.5% | 40.5% | 210 |
| Value-weighted deciles | 34.7% | 57.5% | 179 |
| Published before 1990 | 61.9% | 55.4% | 13 |
| Published 1990 or later | 23.5% | 40.5% | 199 |
| Documented windows only | pooled 35.8% / 49.7%; MP-inspired 39.3% / 56.0% | 212 |
| In-sample BH survivors only | pooled 28.7% / 38.9%; MP-inspired 35.7% / 47.9% | 174 |
| FF5-alpha survivors only | pooled 13.0% / 37.6%; MP-inspired 15.0% / 44.1% | 157 |
| Top-3 journals (JF/JFE/RFS) 2012 or earlier | 20.5% | 37.3% | 119 |
| Good replications only | 26.5% | 42.6% | 158 |
| December (vs January) convention | 27.0% | 42.6% | 212 |

Reading:

0. Pre-sample months. OSAP replications often begin before the source paper's window; 33.2% of baseline "in-sample" months predate it. Restricting to documented windows raises decay on every estimator, so the baseline headline is conservative.
1. Estimator. The aggregation choice spans 42-51% post-publication on the same data. MP's actual normalized design lands at 40.5% but is hypersensitive to near-zero in-sample bases (six anomalies with in-sample means below 10 bps contribute ratio "declines" averaging +213%; excluding sign-flipped anomalies moves the median from 58.8% to 47.3%). No single estimator is the answer; the honest headline is the range.
2. Construction. Value-weighted deciles hit 57.5%, because equal-weighted originals load on microcaps where measured decay compresses.
3. Era composition (observational, hypothesis only). Our 13 pre-1990 classics decay at MP rates; the 199 modern publications decay less. This is consistent with MP's arbitrage-capital story, since post-1995 systematic capital was often already deployed when papers landed. But this analysis measures no arbitrage capital directly, and era proxies also absorb compositional, data-quality, and macro-regime differences, so the mechanism is not identified. The journal-prestige cut does not recover MP's magnitude (37%), so prestige filtering alone is not the story either.
4. Sample definition. The decay estimate conditions on the profitability screen. MP selected anomalies on statistically significant in-sample returns; restricting to this project's own BH in-sample survivors gives 47.9% post-publication (MP-inspired), and the FF5-alpha-survivor subset gives 44.1% with much weaker out-of-sample decay. The headline numbers above pool all 212 regardless of in-sample significance.
5. Ruled out: the January publication proxy (~1pp) and replication-quality mix (good-only approximates full sample).

## 6. Rigor layer

Multiple testing. Of 212 in-sample mean tests, 174 survive Benjamini-Hochberg at 5%. The in-sample effects are broadly real, which makes the out-of-sample shrinkage interpretable as decay rather than discovery failure. After FF5 controls (Newey-West SEs), 157/212 anomalies retain significant intercepts over their available history. That rejects zero conditional alpha under this particular five-factor specification; it is a level statement and does not establish independence from omitted factors, nonlinear exposures, or mining.

Modelled net-of-cost survival under assumed trading frictions. These are not actual investor returns; constant proportional costs are applied monthly.

| One-way cost | Round-trip | Gross-positive post-pub anomalies |
|---|---:|---:|
| 0 bps | 0 bps | 175 / 212 |
| 25 bps | 50 bps | 50 / 212 |
| 50 bps | 100 bps | 9 / 212 |
| 100 bps | 200 bps | 1 / 212 |

Even before demanding statistical significance, roughly 96% of post-publication anomaly returns would not clear 100 bps round-trip costs. For equal-weighted, microcap-loaded portfolios the true monthly cost burden likely exceeds the assumed constant, so these counts are best read as upper bounds on survivability.

Half-lives. The mean long-short return is fit to an exponential decay of the *level*, E[r_t] = a·exp(b·t) with b < 0, by nonlinear least squares on post-publication months (at least 24 observations), with the decay rate's standard error Newey-West HAC robust to serial correlation and heteroskedasticity. A half-life is reported only when all three identification checks clear. First, the asymptotic HAC t-statistic must be at most -1.96. Second, the 97.5th percentile of the moving-block bootstrap distribution of the decay rate (999 replications, 12-month blocks) must be below zero under every seed in a three-seed ensemble, so identification does not depend on the bootstrap draw. The percentile criterion is used because the std-based bootstrap t does not converge for these heavy-tailed refit distributions; it swings by more than a full t-unit across seeds and collapses to near zero at high replication counts for series with pathological refit tails. Third, the implied half-life must be at least 12 months, because monthly long-short data cannot tell a faster decay from a one-time level shift; shorter implied half-lives are treated as outliers masquerading as decay.

Under the full gate 9 of 212 anomalies qualify: IndMom (24 months), DownRecomm (48), ChInvIA (54), BMdec (82), STreversal (112), AnalystRevision (134), EarningsSurprise (157), AnnouncementReturn (174), DivYieldST (373). They are dominated by short-horizon reversal and announcement signals. Of the 14 anomalies that pass the asymptotic check, five are refused. VolumeTrend's bootstrap interval straddles zero, the one genuinely marginal case, disclosed rather than resolved by seed choice. The tang, RIVolSpread, TotalAccruals, and Frontier cases imply half-lives below the measurement floor; these are step-like series whose "fast decay" is a level shift or outlier artifact. The identified set is identical under every shifted seed window (`half_life_seed_stability.json`). Each estimate is also flagged as *extrapolated* if its half-life exceeds the observed post-publication span. None currently trips the flag, but the guard stays in the pipeline so any projection past the data is drawn and labelled as such.

The honest conclusion is that per-anomaly exponential decay of the mean is rarely and imprecisely identified in monthly long-short data, and roughly a third of the estimates that survive asymptotic inference do not survive the resampling and measurement-floor gates. *Figure 2* shows the nine (`full_fig2_half_lives.png`). *Figure 3* shows the survival grid with value labels (`full_fig3_cost_survival.png`).

Portfolio construction. Re-running the pooled regression across five OSAP constructions: in the 22-anomaly starter slice the baseline post-sample t-statistic is -2.15, and it loses significance under every alternative construction (value-weighted deciles t = -0.36, both liquidity screens |t| < 0.66). At full scale the baseline is t = -1.94, and both coefficients hover just below conventional significance across variants. Sign-level, not significance-level, agreement with MP.

## 7. Extensions

1. Secondary, half-life distribution: implemented under a three-part identification gate (asymptotic HAC, seed-ensemble percentile bootstrap, 12-month measurement floor); weakly identified overall (Section 6).
2. Primary, net-of-cost survival: implemented; headline table above.
3. Optional, JKP international comparison: not started; using (CC BY-NC 4.0) with retrieval code published.

## 8. Limitations

- Association, not causation. "Post-publication decay" describes a decline following publication in observational data. There is no untreated control group and no exogenous variation in publication timing. The publication-specific increment is not identified under calendar-month fixed effects, and because publication years are compressed (1973-2016, median 2006), month FE cannot distinguish a small publication effect from none. MP's own month-FE specification went the other way. "Publication destroys predictability" is inherited framing, not an identified mechanism.
- Estimator dependence. The headline magnitudes are ranges across four aggregations, not point estimates. The most MP-faithful estimator (equation-1 normalization) is itself fragile to near-zero in-sample bases and sign flips. The reproduction claim is qualitative, direction and ordering of regime means, never an estimate-by-estimate match.
- Published-only selection. Anomalies enter the sample by having been published; nothing here measures unpublished failures. MP share this constraint.
- Replication data. OSAP portfolios are careful replications, not CRSP-native reconstructions; construction differences versus original papers (and versus MP's own implementations) move levels.
- Date proxy. Publication month is a convention; its measured impact is about 1pp but exact-date robustness remains open. Regime boundaries are calendar-period based to avoid last-trading-day misclassification.
- In-sample window breadth. The baseline keeps 33.2% of months that predate the documented sample start (OSAP replications begin early). The documented-window-only cut raises decay on every estimator (Section 5), so this choice makes the headline conservative rather than flattering. But the regime label "in-sample" should be read as "pre-publication baseline."
- Unconditional regime means pool heterogeneous windows. The fixed-effects regression is the disciplined estimate, and it lands just below conventional significance, so headline language stays at "pattern reproduced," never point-match claimed.
- Cost model is proportional and turnover-blind. Borrow fees, capacity, and impact are absent. For equal-weighted, microcap-loaded portfolios the assumed constant likely understates realized monthly costs, so survival counts are best read as upper bounds. "Survive" always means "positive modelled mean net return," never realized investor profitability.

## 9. Reproducibility and attribution

```powershell
.\.venv\Scripts\python.exe scripts\build_panel.py         # starter panel
.\.venv\Scripts\python.exe scripts\run_scaleup.py        # full 212-anomaly panel + rigor
.\.venv\Scripts\python.exe scripts\run_rigor.py          # starter rigor layer
.\.venv\Scripts\python.exe scripts\run_robustness.py     # variant regressions
.\.venv\Scripts\python.exe scripts\diagnose_decay_gap.py # estimator/composition decomposition
.\.venv\Scripts\python.exe scripts\make_figures.py full  # report figures
.\.venv\Scripts\python.exe scripts\selftest_guards.py    # deterministic guard tests (12/12)
```

Data: Open Source Asset Pricing (Chen & Zimmermann), openassetpricing.com cites Chen & Zimmermann (2022). Factors: Kenneth French Data Library. Design basis: McLean & Pontiff (2016). No raw third-party data is redistributed by this repository.
