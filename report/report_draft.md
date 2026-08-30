# Does Academic Research Still Destroy Stock Return Predictability? Evidence from 212 Anomalies, 1926-2024

**Author:** Ishaan
**Date:** [date]
**Deliverable:** Research note (5-10 pages)

---

## Abstract

I reproduce the central result of McLean and Pontiff (2016) on modern open,
replication-verified data. The sample is 212 published cross-sectional
predictors from the Open Source Asset Pricing (OSAP) project and 173,302
anomaly-months from January 1926 to December 2024. Anomaly returns fall
26-32% out of sample under the ratio estimators, and 40-51% after publication
across all four estimators (month-pooled 26.0%/42.1%; equal-weighted
anomaly-mean 32.1%/50.7%; the original study's own normalized-return design
40.5%/51.3%). The direction matches the original study's ~26% and ~58%, but
the post-publication magnitude sits below it under every defensible
estimator. The normalized design's out-of-sample comparison is unstable,
-17% to +2%, because it divides by near-zero in-sample means. The often-quoted
per-anomaly median (58.8%) overstates the match: 35 of 212 anomalies flip
return sign after publication, mechanically inflating their decline ratios.
Among the 177 sign-consistent anomalies the median decline is 47.3%. The
shortfall concentrates in sample composition. Only 13 of 212 anomalies
predate 1990, and those decay at rates close to the original study's, while
post-1990 publications decay less. The out-of-sample decline survives
calendar-month fixed effects, value weighting, and documented-window
restriction. The publication-specific increment cannot be told apart from
zero under month fixed effects, in a panel where publication timing is
compressed and weakly identified. A modelled round-trip cost screen shows the
economic edge is fragile. 175 of 212 anomalies have a positive
post-publication mean before costs, but only 50 stay positive at 50 bps
round trip, 9 at 100 bps, and 1 at 200 bps. Every statement here describes a
decline that follows publication in observational data; no causal claim is
made.

---

## 1. Introduction

Cross-sectional return predictability is a big literature. Academics document
rules that sort stocks on observable characteristics and find persistent return
spreads between the top and bottom groups. McLean and Pontiff (2016) asked
whether publishing those rules destroys their profitability. They separated
two effects: statistical bias, where returns fall out of sample simply because
the original discovery overfit its own window, and arbitrage, where returns fall
further after publication because investors start trading the rule. Across 97
anomalies, they documented about a 26% out-of-sample decline and about a 58%
decline after publication.

This note redoes that exercise on OSAP, a public project that reconstructs
hundreds of anomalies from their original papers using a shared data source.
The contribution is fourfold. First, the data are open and can be regenerated
from scratch, rather than hand-collected from papers. Second, the sample is
bigger (212 anomalies) and runs twelve years past the original study, into the
modern factor-investing era. Third, every aggregation choice is reported
rather than hidden, because the headline figure is sensitive to it: four
estimators bracket the answer, and no single number is treated as the
reproduction. Fourth, the publishing-date convention is declared and its
sensitivity is measured.

The central finding is a reproduction of a pattern, not an
estimate-by-estimate match. The out-of-sample decline is robust and points the same way as
the original study; the post-publication decline is real in the raw data but
its magnitude depends on the estimator, and the increment specific to
publication itself is suggestive rather than settled.

## 2. Related work and the original design

McLean and Pontiff (2016) is the baseline. Two design choices define their
measurement and are reproduced here.

First, the object of interest is the long-short (LS) return: buying the
stocks a rule selects at the top, shorting those at the bottom, and holding
both for one month. This isolates the cross-sectional spread and removes
market exposure.

Second, the time windows. Every anomaly has a sample end year, the end of
the window in which the original paper discovered the rule, and a publication
year, when the paper came out. McLean and Pontiff put each anomaly-month into
one of three windows relative to these dates:

- In-sample: months on or before the end of the sample window, in which the
  rule was discovered.
- Post-sample, pre-publication: months after the sample end but before the
  paper was published, in which the rule existed but was not yet public.
- Post-publication: months at or after publication.

The out-of-sample decline compares later windows to the in-sample window. It
answers whether the rule's profitability persists outside the window where it
was found. The post-publication decline compares only the post-publication
window, and is the window most likely to reflect arbitrage.

Three differences from the original study are worth stating up front. First,
the publication *month* is not documented in OSAP. I use January of the
documented publication year as the convention. This is declared, not hidden,
and I measure its cost in Section 6, where changing the convention to December
moves pooled decay by about one percentage point. Second, the data are OSAP
replications, not raw CRSP/Compustat data, so construction choices such as
NYSE breakpoints are inherited from the replication project. Third, MP's
97-anomaly list was hand-collected and is not fully reproducible from OSAP
metadata; the closest defensible approximation (top-3 finance journals) is
reported as a robustness cut, not silently substituted.

## 3. Data

The sample comes from the OSAP release `202510` (October 2025, v2.0.0). The
predictor universe is all documented cross-sectional signals with a long-short
monthly return series and complete date metadata. After applying the
predeclared filter of at least 24 in-sample months, the sample is:

| Quantity | Value |
|---|---:|
| Anomalies | 212 |
| Anomaly-months | 173,302 |
| Start | January 1926 |
| End | December 2024 |
| Regime observations | see Table 2 |

Every anomaly has non-missing sample start and end years and a publication
year, and no anomaly violates the requirement that publication follow sample
end. Anomaly returns are expressed as monthly decimals, converted once from
percentage points, so there is a single unit throughout.

**Table 1. Data summary.**

| Statistic | Value |
|---|---:|
| Predictors available | 212 |
| Anomalies kept | 212 |
| Anomalies dropped (thin in-sample) | 0 |
| Total observations | 173,302 |
| Date range | 1926-01 to 2024-12 |
| Factor-control window | FF5 begins 1963-07 |
| Replication quality: good / fair / distant / lack-data | 158 / 39 / 7 / 8 |

*Note: the 24-in-sample-month filter excluded no anomalies; all counts equal
the full documented universe. Replication quality is OSAP's own classification.*

The factor controls are the Fama-French five factors from the Ken French Data
Library (market, size, value, profitability, investment), available from July
1963 onward. Robustness constructions use OSAP equal- and value-weighted
deciles and two liquidity screens, so the microcap channel can be isolated.

## 4. Method

### 4.1 Regime assignment

Each anomaly-month is assigned exactly one regime. For anomaly *i* at month
*t*, let *Sᵢ* denote the sample end year and *Pᵢ* the publication-month
proxy (January of the publication year). Then:

- In-sample: month *t* is on or before December of the sample end year.
- Post-sample, pre-publication: month *t* is after the sample end year and before *Pᵢ*.
- Post-publication: month *t* is on or after *Pᵢ*.

The regime labels are exhaustive and non-overlapping. Boundaries are compared
as calendar periods, not raw timestamps. OSAP month labels are last-trading-day
timestamps (for example, 1998-01-30), so comparing raw timestamps against
month-end boundaries would misclassify the publication month itself for 46 of
212 anomalies. The period convention classifies every month of the publication
month into the post-publication regime.

### 4.2 Decay estimators

Let *rᵢₜ* be the return of anomaly *i* in month *t*, and *Rᵢ* the set of an
anomaly's months in a given regime. Four estimators are used, because they
answer different questions and the answer is sensitive to the choice.

Month-pooled. The mean return in a regime is the average over all
anomaly-months in that regime:

*μ^pooled(R) = (1 / |R|) Σ₍ᵢ,ₜ∈R) rᵢₜ.*

This weights anomalies with long histories more heavily. It is the simplest
and the most common, but it is not the original study's estimator.

Equal-weighted anomaly-mean (MP-inspired). Average each anomaly's mean
within the regime first, then compare: *μᵢ(R) = (1 / |Rᵢ|) Σₜ rᵢₜ*, and the
regime mean is the average of *μᵢ(R)* across anomalies. This gives equal
weight to every anomaly and is the closest simple analogue to the original
study, but it is not literally MP's design.

Median anomaly. Compute the per-anomaly decay ratio and take its median.
This is robust to a small number of anomalies with very short histories whose
ratios are extreme. It is mechanically distorted when an anomaly's
post-publication mean flips sign relative to its in-sample mean, because the
ratio then exceeds 100% in magnitude arbitrarily. The median over
sign-consistent anomalies is therefore reported alongside the raw median.

MP equation-1 normalized. Normalize each anomaly-month return by that
anomaly's in-sample mean, so the in-sample normalized mean is 1, then compare
regime means of the normalized returns. This is the original study's actual
Table III design. It requires a positive in-sample base (2 of 212 anomalies
excluded) and is highly sensitive to near-zero bases, which is why it is
reported but not used as the headline.

For each estimator, decay in a later regime *L* relative to the in-sample
regime *I* is:

*decay = 1 - μ(L) / μ(I)*

reported as a percentage. A positive decay means returns fell.

### 4.3 Panel regression

The disciplined estimate of both declines is the fixed-effects panel
regression:

* rᵢₜ = αᵢ + β₁ PostSampleᵢₜ + β₂ PostPublicationᵢₜ + εᵢₜ,*

where αᵢ is an anomaly fixed effect absorbing each anomaly's average level,
and PostSample and PostPublication are dummy variables equal to one in their
respective regimes. The model is estimated by panel ordinary least squares
with standard errors clustered by calendar month, which respects the fact that
returns of different anomalies in the same month are correlated.

The post-sample dummy is one in both the post-sample and post-publication
regimes, so β₁ measures the total drop once an anomaly leaves its in-sample
window. The post-publication dummy is one only after publication, so β₂
measures the additional drop specific to publication.

Two robustness specifications are reported. The first adds calendar-month
fixed effects, absorbing common macro shocks that move all anomalies together
in a given month. The second clusters standard errors by both anomaly and
month, allowing for two-way dependence.

### 4.4 Cost model

Long-short returns from OSAP carry no holdings, turnover, or execution prices,
so any cost deduction is an assumption. A monthly round-trip cost is applied
as a constant: a one-way cost of *c* basis points implies a round-trip cost of
*2c* basis points, equivalent to *2c / 10000* in decimal units. The
net-of-cost return is *rᵢₜ - 2c / 10000*. For each cost level, an anomaly is
counted as surviving if its mean post-publication return net of cost is
positive.

### 4.5 Multiple testing and factor controls

Two additional analyses establish that the in-sample effects are real rather
than discovery artifacts. First, a one-sample mean test is run for each
anomaly in its in-sample window, and the resulting 212 p-values are corrected
for multiple testing with the Benjamini-Hochberg procedure, which controls
the false discovery rate. Second, each anomaly's return over its available
history is regressed on the five Fama-French factors with Newey-West standard
errors, and the intercept (alpha) is tested. A significant alpha means the
anomaly's return is not fully explained by the five known factor exposures;
it is a level statement under this particular five-factor specification, not
proof of independence from omitted factors or data mining.

### 4.6 Half-life estimation

For anomalies with at least 24 post-publication months, the mean long-short
return is fit to an exponential decay of the *level* by nonlinear least
squares:

* rᵢₜ = a · exp(b (t - tₚ)) + uᵢₜ,   b < 0,*

where *tₚ* is the publication month and *t - tₚ* is months since publication.
The mean return halves in *ln(2) / (-b)* months. The decay-rate standard error
is Newey-West (HAC) robust to serial correlation and heteroskedasticity.

A half-life is reported only if *a > 0*, the slope is negative, and all three
identification checks clear. First, the asymptotic HAC t-statistic must be at
most -1.96. Second, the 97.5th percentile of the moving-block bootstrap
distribution of the decay rate (999 replications, 12-month blocks) must be
below zero under every seed in a three-seed ensemble, so identification does
not depend on the bootstrap draw. The percentile criterion is used because the
std-based bootstrap t does not converge for these heavy-tailed refit
distributions. Third, the implied half-life must be at least 12 months, because
monthly long-short data cannot tell a faster decay from a one-time level shift.
Otherwise the half-life is reported missing. Each identified estimate is also
flagged as *extrapolated* when its half-life runs past the observed
post-publication window. That is a projection of the fitted line beyond the
data rather than a measured decay, and those estimates are drawn distinctly in
Figure 3. An earlier draft regressed *ln|rᵢₜ|* on event time. That measured
shrinkage of absolute-return magnitude, dominated by the smallest-|r| months,
rather than decay of the mean. The level model above corrects it.

## 5. Results

### 5.1 Regime means and decay

**Table 2. Mean monthly return by regime (month-pooled, all 212 anomalies).**

| Regime | Mean (%/mo) | Decline vs in-sample |
|---|---:|---:|
| In-sample | 0.581 | - |
| Post-sample, pre-publication | 0.430 | -26.0% |
| Post-publication | 0.337 | -42.1% |

*Note: month-pooled means weight each anomaly-month equally, so long-history
anomalies count more. Decimals are rounded; percentages computed before rounding.*

Returns fall monotonically across the three regimes. The in-sample mean is
0.581% per month; by the post-publication window it is 0.337%, a decline of
42.1% under the month-pooled estimator.

**Table 3. Decay by estimator.**

| Estimator | Out-of-sample | Post-publication |
|---|---:|---:|
| Month-pooled | 26.0% | 42.1% |
| Equal-weighted anomaly-mean (MP-inspired) | 32.1% | 50.7% |
| Median anomaly (all 212) | 26.2% | 58.8% |
| Median anomaly, sign-consistent only | - | 47.3% |
| MP equation-1 normalized | 1.5% | 40.5% |

*Note: the sign-consistent median excludes the 35 of 212 anomalies whose
post-publication mean has the opposite sign to their in-sample mean; for
those, the ratio mechanically exceeds 100% in magnitude (e.g., an anomaly
moving from +0.03%/mo in-sample to -0.35%/mo after publication reads as a
1453% decline). The normalized design excludes 2 anomalies with non-positive
in-sample bases. n = 212 except as noted.*

The estimator matters. Across the four defensible aggregations the
post-publication decline spans roughly 40-51%; the raw median's apparent
match to the original study's 58% is an artifact of the sign-flipped
anomalies, not a reproduction. Reporting all four removes estimator choice as
a hidden degree of freedom.

Figure 1 plots the mean long-short return by months since publication for
the full sample, with the publication convention marked at zero. The
pre-publication period is volatile and largely positive; the post-publication
period is lower on average, consistent with the decay in Table 2.

### 5.2 Panel regression

**Table 4. Fixed-effects panel regression of anomaly returns on regime
dummies.**

| Specification | Post-sample β (%/mo) | t | Post-publication β (%/mo) | t |
|---|---:|---:|---:|---:|
| Baseline (anomaly FE, month-cluster) | -0.145 | -1.94 | -0.127 | -1.67 |
| + calendar-month FE | -0.245 | -4.08 | +0.000 | +0.01 |
| Two-way cluster (anomaly x month) | -0.145 | -1.84 | -0.127 | -1.55 |

*Note: 212 anomalies, 173,302 anomaly-months. Standard errors clustered by
calendar month (baseline) or by anomaly and month (two-way).*

The baseline coefficient on post-sample is -0.145% per month with a
t-statistic of -1.94, and the post-publication increment is -0.127% per month
with a t-statistic of -1.67. Both sit just below the conventional 1.96
threshold. They agree in sign with the raw regime means but are attenuated,
because the fixed effects absorb level differences and the two dummy variables
split overlapping tails.

Adding calendar-month fixed effects strengthens the post-sample decline to
-0.245% per month (t = -4.08), well past conventional significance. But the
post-publication increment collapses to essentially zero (t = +0.01). How to
read that null matters. Publication years in this panel are compressed into
1973-2016 (median 2006), 144 of 624 calendar months have over 90% of active
anomalies already post-publication, and the 13 pre-1990 publications contribute
only 12.8% of post-publication anomaly-months. Under month fixed effects, β₂ is
identified only from the thin cross-sectional wedge where published and
unpublished anomalies coexist. So the honest reading is that month fixed
effects cannot distinguish a publication effect here, not that the effect is
absent. The original study's own month-fixed-effects specification retained a
large publication decline. The out-of-sample shrinkage is the robust component
across specifications; the post-publication increment is suggestive and
unidentified under this design. Two-way clustering leaves the baseline
inference essentially unchanged at t = -1.84 and t = -1.55.

### 5.3 Multiple testing and factor controls

**Table 5. Multiple-testing and factor-control results.**

| Check | Surviving / total |
|---|---:|
| In-sample mean significant, BH-corrected | 174 / 212 |
| FF5 alpha significant over full history, BH-corrected | 157 / 212 |

*Note: BH is the Benjamini-Hochberg false-discovery-rate correction at the
five percent level. FF5 alphas use Newey-West standard errors; the estimation
window starts July 1963 for every anomaly (factor availability).*

Of 212 in-sample mean tests, 174 survive Benjamini-Hochberg correction at the
five percent level. The in-sample effects are broadly real, so the later
shrinking is decay rather than the failure of weak rules to persist. After
controlling for the five Fama-French factors, 157 of 212 anomalies retain a
significant intercept. This rejects a zero conditional alpha under this
particular five-factor specification. It is a level statement and does not
establish independence from omitted factors, nonlinear exposures, or data
mining.

### 5.4 Cost survival

**Table 6. Anomalies with positive mean post-publication return, net of
modelled round-trip cost.**

| One-way cost | Round-trip cost | Positive post-pub anomalies |
|---:|---:|---:|
| 0 bps | 0 bps | 175 / 212 |
| 2.5 bps | 5 bps | 158 / 212 |
| 5 bps | 10 bps | 147 / 212 |
| 7.5 bps | 15 bps | 135 / 212 |
| 10 bps | 20 bps | 118 / 212 |
| 12.5 bps | 25 bps | 104 / 212 |
| 15 bps | 30 bps | 88 / 212 |
| 20 bps | 40 bps | 64 / 212 |
| 25 bps | 50 bps | 50 / 212 |
| 50 bps | 100 bps | 9 / 212 |
| 100 bps | 200 bps | 1 / 212 |

*Note: a constant proportional monthly cost is subtracted from every
anomaly-month; "survive" means a positive mean net return, not realized
investor profitability. The cost ladder is a sensitivity grid, not an estimate
of realized trading costs, which OSAP returns cannot identify.*

The economic edge is fragile. At zero cost, 175 of 212 anomalies have a
positive post-publication mean. The count falls steeply as the assumed cost
rises: 50 survive at 50 bps round trip, 9 at 100 bps round trip, and a single
anomaly at 200 bps round trip. For equal-weighted, microcap-loaded portfolios
the true monthly cost burden likely exceeds the assumed constant, so these
counts are best read as upper bounds. Figure 2 shows the survival counts
across the cost grid for all three regimes.

### 5.5 Half-lives

**Table 7. Post-publication half-lives, statistically identifiable at 5%.**
(Mean-return level fitted to exponential decay by NLS; identification
requires the asymptotic HAC t-statistic, a negative bootstrap percentile
under every seed in a three-seed ensemble, and a half-life of at least 12
months.)

| Anomaly | Half-life (months) |
|---|---:|
| IndMom | 24 |
| DownRecomm | 48 |
| ChInvIA | 54 |
| BMdec | 82 |
| STreversal | 112 |
| AnalystRevision | 134 |
| EarningsSurprise | 157 |
| AnnouncementReturn | 174 |
| DivYieldST | 373 |

*Note: requires at least 24 post-publication months, a positive intercept, a
negative decay rate, and all three identification gates. Five further
anomalies pass the asymptotic gate but are refused: four imply half-lives
below the 12-month measurement floor (step-like or outlier-driven fits), and
one (VolumeTrend) has a bootstrap interval that straddles zero.*

Under the full gate, only 9 of 212 anomalies have a post-publication mean
decline that is statistically confirmed and slow enough to be measurable from
monthly data. Their half-lives range from 24 months (IndMom) to 373 months
(DivYieldST), and the set is dominated by short-horizon reversal and
announcement signals whose post-publication mean visibly collapses.

The bootstrap gate matters in practice. Of the 14 anomalies that pass the
asymptotic HAC check, five are refused. Four fail because their implied
half-lives fall below the 12-month measurement floor, where a one-time level
shift or a couple of outlier months fits as implausibly fast decay. The
clearest case is tang, a tangency-portfolio combination signal, whose
post-publication months 0-11 average +2.6%/mo and every later year averages
about zero, and whose implied 4-month half-life is an artifact. The fifth,
VolumeTrend, is refused because its bootstrap interval straddles zero. The
seed-ensemble design means no reported identification depends on the bootstrap
draw: the identified set is identical under every shifted three-seed window.

Each estimate is also flagged as *extrapolated* in the pipeline when its
half-life runs past the observed post-publication span. That is a projection
past the data rather than a measured decay, and those estimates are drawn
hatched in Figure 3. None of the nine currently trips the flag. Per-anomaly
exponential decay of the mean is rarely and imprecisely identified in monthly
long-short data, and 5 of the 14 estimates that survive asymptotic inference
do not survive the resampling and measurement-floor gates. Figure 3 plots
these nine.

## 6. Robustness and decomposition

**Table 8. Decay under alternative cuts.**

| Cut | Out-of-sample | Post-publication | n |
|---|---:|---:|---:|
| Full panel, month-pooled | 26.0% | 42.1% | 212 |
| Full panel, equal-weighted anomaly-mean | 32.1% | 50.7% | 212 |
| Median anomaly (all) | 26.2% | 58.8% | 212 |
| Median anomaly, sign-consistent | - | 47.3% | 177 |
| Value-weighted deciles | 34.7% | 57.5% | 179 |
| Published before 1990 | 61.9% | 55.4% | 13 |
| Published 1990 or later | 23.5% | 40.5% | 199 |
| Documented windows only (equal-weighted) | 39.3% | 56.0% | 212 |
| In-sample BH survivors only (equal-weighted) | 35.7% | 47.9% | 174 |
| FF5-alpha survivors only (equal-weighted) | 15.0% | 44.1% | 157 |
| Top-3 journals, 2012 or earlier | 20.5% | 37.3% | 119 |
| Good replications only | 26.5% | 42.6% | 158 |
| December convention | 27.0% | 42.6% | 212 |

*Note: month-pooled aggregation except where stated. n is the number of
anomalies contributing; decile variants natively cover 179 predictors.*

Pre-sample months. OSAP replications often begin before the source paper's
documented window. 33.2% of baseline in-sample months predate it. Restricting
to the documented window raises decay on every estimator (pooled
post-publication decay 49.7%; equal-weighted 56.0%), so the baseline headline
is conservative, not inflated.

Estimator choice. The aggregation choice spans 42-51% post-publication on
the same data. MP's actual normalized design lands at 40.5% but is
hypersensitive to near-zero in-sample bases: six anomalies with in-sample
means below 10 basis points contribute ratio "declines" averaging +213%. The
decay estimate therefore conditions on the profitability screen as well. The
original study selected anomalies on statistically significant in-sample
returns, and restricting to this project's own BH in-sample survivors gives
47.9% post-publication (equal-weighted), while the FF5-alpha-survivor subset
gives 44.1% with much weaker out-of-sample decay.

Construction. Value-weighted deciles reach 57.5%, close to the original
study. Equal-weighted originals load on microcaps, where measured decay is
compressed.

Era composition. Only 13 of 212 anomalies predate 1990. These 13 decay at
rates close to the original study's, 61.9% out of sample and 55.4%
post-publication. The 199 anomalies published in 1990 or later decay less,
23.5% and 40.5%. This is consistent with, though not proof of, the hypothesis
that arbitrage capital was already deployed against modern anomalies by the
time they were published. The analysis measures no arbitrage capital
directly, and era proxies also absorb compositional, data-quality, and macro
differences, so the mechanism is not identified.

Portfolio constructions (regression). Re-running the pooled regression
across five OSAP constructions: in the 22-anomaly starter slice the baseline
post-sample t-statistic is -2.15 and loses significance under every
alternative construction (value-weighted deciles t = -0.36; both liquidity
screens |t| < 0.66). At full scale the baseline is t = -1.94, and both
coefficients hover just below conventional significance across variants. The
sign of both effects survives everywhere; conventional significance does not.

Ruled out. The January publication proxy moves pooled decay by about one
percentage point, so the date convention is not the driver. Replication
quality is also not the driver: the good-replication-only subsample gives a
post-publication decay of 42.6%, essentially identical to the full sample.
Journal prestige is not the driver either: the top-3-finance-journal cut
gives 37.3%, below the full-sample number.

## 7. Discussion and conclusion

The results reproduce the central pattern of McLean and Pontiff (2016) on
modern open data. Published stock-selection rules earn less after their
publication. The direction and the ordering of regime means match; the
magnitude sits below the original study's under every defensible estimator,
and the gap is explained by sample composition and construction rather than
by date conventions or replication quality.

The strongest statement is about the out-of-sample decline. It survives the
checks this design can run: calendar-month fixed effects, two-way clustering,
value weighting (sign only; significance attenuates), the documented-window
cut, and the liquidity-screen constructions. It attenuates in the
profitability-screened subsamples, and the starter-slice regressions lose
significance under every alternative construction. Whatever the mechanism,
published rules tend not to be as profitable outside the window in which they
were discovered.

The weaker statement is about publication itself. The additional decline
specific to the post-publication window cannot be distinguished from zero
under calendar-month fixed effects. Because publication years are compressed
(1973-2016, median 2006), month fixed effects cannot distinguish a small
publication effect from none in this panel. The original study's own
month-fixed-effects specification went the other way, so the honest reading is
that this design cannot adjudicate the publication-specific increment. The
post-publication decline as a whole, which includes continued out-of-sample
shrinkage, is real in the raw data. The increment specific to the act of
publication is suggestive, not established.

This is partly a story about economics and partly about measurement. Anomaly
returns are real but small, and almost none of them clear realistic
round-trip transaction costs. Only a handful show a statistically
identifiable post-publication decay once resampling inference is demanded.
These are the limits of monthly, replication-level long-short data, and the
tables above state them plainly.

## 8. Limitations

- Association, not causation. Post-publication decay describes a decline
  following publication in observational data. There is no untreated control
  group and no exogenous variation in publication timing. The
  publication-specific increment is not identified under calendar-month fixed
  effects, and publication timing offers weak identification in this panel,
  so the null is "cannot distinguish," not "no effect." Language such as
  "publication destroys predictability" is inherited framing, not an
  identified mechanism.
- Estimator dependence. The headline magnitudes are ranges across four
  aggregations, not point estimates. The most MP-faithful estimator
  (equation-1 normalization) is fragile to near-zero in-sample bases and sign
  flips. The reproduction claim is qualitative, never an estimate-by-estimate
  match.
- Published-only selection. Anomalies enter the sample by having been
  published. Nothing here measures unpublished failures. McLean and Pontiff
  share this constraint.
- Replication data. OSAP portfolios are careful replications, not raw
  CRSP-native reconstructions. Construction differences versus the original
  papers move levels.
- Date proxy. Publication month is a convention. Its measured impact is
  about one percentage point, but exact-date robustness remains open.
- In-sample window breadth. The baseline keeps 33.2% of months that
  predate the documented sample start. The documented-window-only cut raises
  decay on every estimator, so this choice makes the headline conservative.
  The label "in-sample" should be read as "pre-publication baseline."
- Cost model is proportional and turnover-blind. Borrow fees, capacity,
  and impact are absent. For equal-weighted, microcap-loaded portfolios the
  assumed constant likely understates realized monthly costs, so survival
  counts are best read as upper bounds. "Survive" means "positive modelled
  mean net return," never realized investor profitability.

## 9. Reproducibility

All numbers trace to the committed scripts below, run against the pinned OSAP
release `202510`.

```powershell
.\.venv\Scripts\python.exe scripts\build_panel.py
.\.venv\Scripts\python.exe scripts\run_scaleup.py
.\.venv\Scripts\python.exe scripts\run_rigor.py
.\.venv\Scripts\python.exe scripts\run_robustness.py
.\.venv\Scripts\python.exe scripts\diagnose_decay_gap.py
.\.venv\Scripts\python.exe scripts\make_figures.py full
.\.venv\Scripts\python.exe scripts\selftest_guards.py
```

The Table 4 baseline, month-fixed-effects, and two-way-cluster rows are
produced by `run_scaleup.py`; the decomposition cuts in Table 8 by
`diagnose_decay_gap.py`; `selftest_guards.py` runs twelve deterministic
adversarial tests of the pipeline's input guards and identification gates.

Data: Open Source Asset Pricing (Chen and Zimmermann, 2022),
openassetpricing.com. Factors: Kenneth French Data Library. Design basis:
McLean and Pontiff (2016). No raw third-party data is redistributed by this
repository.

## References

Benjamini, Y., and Y. Hochberg. 1995. "Controlling the False Discovery Rate:
A Practical and Powerful Approach to Multiple Testing." *Journal of the
Royal Statistical Society, Series B* 57 (1): 289-300.

Chen, A. Y., and T. Zimmermann. 2022. "Open Source Cross-Sectional Asset
Pricing." *Critical Finance Review* 11 (2): 207-264.

Fama, E. F., and K. R. French. 2015. "A Five-Factor Asset Pricing Model."
*Journal of Financial Economics* 116 (1): 1-22.

French, K. R. Ken French Data Library. Tuck School of Business, Dartmouth
College. https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html.

McLean, R. D., and J. Pontiff. 2016. "Does Academic Research Destroy Stock
Return Predictability?" *Journal of Finance* 71 (1): 5-32.

Newey, W. K., and K. D. West. 1987. "A Simple, Positive Semi-Definite,
Heteroskedasticity and Autocorrelation Consistent Covariance Matrix."
*Econometrica* 55 (3): 703-708.
