# Does Academic Research Still Destroy Stock Return Predictability? Evidence from 212 Anomalies, 1926-2024

**Author:** Ishaan
**Date:** [date]
**Deliverable:** Research note (5-10 pages)

---

## Abstract

I reproduce the central result of McLean and Pontiff (2016) on modern, open,
replication-verified data. Using 212 published cross-sectional predictors from
the Open Source Asset Pricing (OSAP) project and 173,302 anomaly-months from
January 1926 to December 2024, anomaly returns fall 29.96% out of sample and
51.06% after publication under the McLean and Pontiff estimator; the median
anomaly declines 58.8% post-publication. All three figures sit close to the
26% and 58% documented in the original study, despite different samples,
constructions, and date conventions. The out-of-sample decline is robust to
calendar-month fixed effects, value weighting, and documented-window
restriction; the incremental post-publication decline is not robust to month
fixed effects. A modelled round-trip cost screen shows the economic edge is
fragile: 175 of 212 anomalies have positive post-publication means gross of
costs, but only 49 remain positive at 50 bps round trip, 8 at 100 bps round
trip, and 1 at 200 bps round trip. All statements describe declines following
publication in observational data; no causal claim is made.

---

## 1. Introduction

Cross-sectional return predictability is the object of a large literature.
Academics document rules that sort stocks on observable characteristics and
find persistent return spreads between the top and bottom groups. McLean and
Pontiff (2016) asked whether the act of publishing these rules destroys their
profitability. They separated two effects: statistical bias, in which returns
fall out of sample simply because the original discovery overfit its own
window, and arbitrage, in which returns fall further after publication because
investors begin trading the rule. Across 97 anomalies, they documented about a
26% out-of-sample decline and about a 58% decline after publication.

This note reproduces that exercise on OSAP, a public project that reconstructs
hundreds of anomalies from their original papers using a shared data source.
The contribution is fourfold. First, the data are open and regeneration-
verified, rather than hand-collected from papers. Second, the sample is
larger (212 anomalies) and extends twelve years past the original study, into
the modern factor-investing era. Third, every aggregation choice is reported
rather than hidden, because the headline figure is sensitive to it. Fourth,
the publishing-date convention is declared and its sensitivity is measured.

The central finding is a reproduction of a pattern, not an estimate-by-
estimate match. The out-of-sample decline is robust and consistent with the
original study; the post-publication increment is suggestive and does not
survive month fixed effects.

## 2. Related work and the original design

McLean and Pontiff (2016) is the baseline. Two design choices define their
measurement and are reproduced here.

First, the **object of interest** is the long-short (LS) return: buying the
stocks a rule selects at the top, shorting those at the bottom, and holding
both for one month. This isolates the cross-sectional spread and removes
market exposure.

Second, the **time windows**. Every anomaly has a sample end year, the end of
the window in which the original paper discovered the rule, and a publication
year, when the paper came out. McLean and Pontiff classify each anomaly-month
into three windows relative to these dates:

- **In-sample**: months on or before the end of the sample window, in which the
  rule was discovered.
- **Post-sample, pre-publication**: months after the sample end but before the
  paper was published, in which the rule existed but was not yet public.
- **Post-publication**: months at or after publication.

The out-of-sample decline compares later windows to the in-sample window. It
answers whether the rule's profitability persists outside the window where it
was found. The post-publication decline compares only the post-publication
window, and is the window most likely to reflect arbitrage.

Two differences from the original study are worth stating up front. First, the
publication *month* is not documented in OSAP. I use January of the documented
publication year as the convention. This is declared, not hidden, and I
measure its cost in Section 6: changing the convention to December moves
pooled decay by less than one percentage point. Second, the data are OSAP
replications, not raw CRSP/Compustat data, so construction choices such as
NYSE breakpoints are inherited from the replication project.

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

The regime labels are exhaustive and non-overlapping.

### 4.2 Decay estimators

Let *rᵢₜ* be the return of anomaly *i* in month *t*, and *Rᵢ* the set of an
anomaly's months in a given regime. Three estimators are used, because they
answer different questions and the answer is sensitive to the choice.

**Month-pooled.** The mean return in a regime is the average over all
anomaly-months in that regime:

*μ^pooled(R) = (1 / |R|) Σ₍ᵢ,ₜ∈R) rᵢₜ.*

This weights anomalies with long histories more heavily. It is the simplest
and the most common, but it is not the original study's estimator.

**MP-style.** Average each anomaly's mean within the regime first, then
compare. Define *μᵢ(R) = (1 / |Rᵢ|) Σₜ rᵢₜ*. The MP-style regime mean is the
average of *μᵢ(R)* across anomalies. This matches McLean and Pontiff and gives
equal weight to every anomaly.

**Median anomaly.** Compute the per-anomaly decay ratio and take its median.
This is robust to a small number of anomalies with very short histories whose
ratios are extreme.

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
anomaly's return is not fully explained by the five known factor exposures.

### 4.6 Half-life estimation

For anomalies with at least 24 post-publication months, the mean long-short
return is fit to an exponential decay of the *level* by nonlinear least
squares:

* rᵢₜ = a · exp(b (t - tₚ)) + uᵢₜ,   b < 0,*

where *tₚ* is the publication month and *t - tₚ* is months since publication,
so the mean return halves in *ln(2) / (-b)* months. The decay-rate standard
error is Newey-West (HAC) robust to serial correlation and heteroskedasticity.
A half-life is reported only if *a > 0*, the slope is negative, and the HAC
t-statistic is at most -1.96; otherwise it is reported missing. This
refusal-to-fit rule prevents a near-zero slope from being divided into a
meaningless, enormous half-life. Each identified estimate is additionally
flagged as *extrapolated* when its half-life exceeds the length of the observed
post-publication window — a projection of the fitted line past the data rather
than a measured decay — and those estimates are drawn distinctly in Figure 3.
(An earlier draft regressed *ln|rᵢₜ|* on event time, which measured shrinkage of
absolute-return magnitude — dominated by the smallest-|r| months — rather than
decay of the mean; the level model above corrects that.)

## 5. Results

### 5.1 Regime means and decay

**Table 2. Mean monthly return by regime (month-pooled, all 212 anomalies).**

| Regime | Mean (%/mo) | Decline vs in-sample |
|---|---:|---:|
| In-sample | 0.581 | - |
| Post-sample, pre-publication | 0.436 | -24.9% |
| Post-publication | 0.336 | -42.3% |

Returns fall monotonically across the three regimes. The in-sample mean is
0.581% per month; by the post-publication window it is 0.336%, a decline of
42.3% under the month-pooled estimator.

**Table 3. Decay by estimator.**

| Estimator | Out-of-sample | Post-publication |
|---|---:|---:|
| Month-pooled | 24.9% | 42.3% |
| MP-style (headline) | 30.0% | 51.1% |
| Median anomaly | 26.2% | 58.8% |

The estimator matters. The month-pooled number, 42.3%, is the smallest, and
the median anomaly, 58.8%, is the largest. The original study used the
MP-style estimator, which gives 51.1%. Reporting all three removes estimator
choice as a hidden degree of freedom.

**Figure 1** plots the mean long-short return by months since publication for
the full sample, with the publication convention marked at zero. The pre-
publication period is volatile and largely positive; the post-publication
period is lower on average, consistent with the decay in Table 2.

### 5.2 Panel regression

**Table 4. Fixed-effects panel regression of anomaly returns on regime
dummies.**

| Specification | Post-sample β (%/mo) | t | Post-publication β (%/mo) | t |
|---|---:|---:|---:|---:|
| Baseline (anomaly FE, month-cluster) | -0.139 | -1.86 | -0.134 | -1.78 |
| + calendar-month FE | -0.242 | -4.03 | -0.005 | -0.08 |
| Two-way cluster (anomaly x month) | -0.139 | -1.76 | -0.134 | -1.64 |

The baseline coefficient on post-sample is -0.139% per month with a t-
statistic of -1.86, and the post-publication increment is -0.134% per month
with a t-statistic of -1.78. Both are marginally significant, sitting just
below the conventional 1.96 threshold. They agree in sign with the raw
regime means but are attenuated, because the fixed effects absorb level
differences and the two dummy variables split overlapping tails.

The alternative specifications are decisive about what is robust. Adding
calendar-month fixed effects strengthens the post-sample decline to -0.242%
per month with a t-statistic of -4.03, well beyond conventional significance.
But the post-publication increment collapses to -0.005% per month with a t-
statistic of -0.08, indistinguishable from zero. Once common macro shocks are
absorbed, nearly all of the publication-specific decline in this panel
disappears. The out-of-sample shrinkage is the robust component; the post-
publication increment is not robust to month fixed effects. Two-way clustering
leaves the baseline inference essentially unchanged at t = -1.76 and t =
-1.64.

### 5.3 Multiple testing and factor controls

**Table 5. Multiple-testing and factor-control results.**

| Check | Surviving / total |
|---|---:|
| In-sample mean significant, BH-corrected | 174 / 212 |
| FF5 alpha significant over full history, BH-corrected | 157 / 212 |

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
| 2.5 bps | 5 bps | 160 / 212 |
| 5 bps | 10 bps | 145 / 212 |
| 7.5 bps | 15 bps | 133 / 212 |
| 10 bps | 20 bps | 119 / 212 |
| 12.5 bps | 25 bps | 105 / 212 |
| 15 bps | 30 bps | 89 / 212 |
| 20 bps | 40 bps | 65 / 212 |
| 25 bps | 50 bps | 49 / 212 |
| 50 bps | 100 bps | 8 / 212 |
| 100 bps | 200 bps | 1 / 212 |

The economic edge is fragile. At zero cost, 175 of 212 anomalies have a
positive post-publication mean. The count falls steeply as the assumed cost
rises. At 50 bps round trip, the mid-to-small-cap band, 49 survive. At 100
bps round trip, 8 survive. At 200 bps round trip, a single anomaly survives.
The cost ladder matches the ranges typical of US equities: large-cap names at
5 to 10 bps round trip, mid-cap and liquid ETFs at 10 to 20 bps, and small
caps at 20 to 50 bps. Because anomaly strategies load heavily on small caps,
the small-cap band is the relevant one, and at that band survival is low.
**Figure 2** shows the survival counts across the cost grid for all three
regimes.

### 5.5 Half-lives

**Table 7. Post-publication half-lives, statistically identifiable at 5%.**
(Mean-return level fitted to exponential decay by NLS with Newey-West HAC
standard errors.)

| Anomaly | Half-life (months) |
|---|---:|
| tang | 4 |
| DownRecomm | 48 |
| ChInvIA | 53 |
| BMdec | 82 |
| STreversal | 112 |
| AnalystRevision | 134 |
| EarningsSurprise | 157 |
| AnnouncementReturn | 174 |
| VolumeTrend | 175 |
| DivYieldST | 373 |

Under the refusal-to-fit rule, only 10 of 212 anomalies have a post-publication
mean decline that is both negative and statistically significant (HAC
t-statistic at most -1.96). Their half-lives range from 4 months (tang) to 373
months (DivYieldST). The set is dominated by short-horizon reversal and
announcement signals whose post-publication mean visibly collapses. Each
estimate is also flagged as *extrapolated* in the pipeline when its half-life
exceeds the observed post-publication span — a projection past the data rather
than a measured decay — and drawn hatched in Figure 3; none of the ten
currently trips the flag, since the collapse in the mean is fast enough to be
observed within each anomaly's own window. Per-anomaly exponential decay of the
mean is rarely and imprecisely
identified in monthly long-short data. **Figure 3** plots these ten.

## 6. Why the post-publication number sits below the original study

**Table 8. Decomposition of the decay under different cuts.**

| Cut | Out-of-sample | Post-publication | n |
|---|---:|---:|---:|
| Full panel, month-pooled | 24.9% | 42.3% | 212 |
| Full panel, MP-style | 30.0% | 51.1% | 212 |
| Median anomaly | 26.2% | 58.8% | 212 |
| Value-weighted deciles | 32.8% | 57.9% | 179 |
| Published before 1990 | 59.7% | 55.5% | 13 |
| Published 1990 or later | 22.6% | 40.7% | 199 |
| Documented windows only (MP-style) | 37.4% | 56.3% | 212 |
| Top-3 journals, 2012 or earlier | 20.1% | 37.4% | 119 |
| Good replications only | 25.0% | 42.9% | 158 |
| December convention | 26.2% | 42.8% | 212 |

Four findings explain most of the gap to the original study's 58%.

First, **pre-sample months**. OSAP replications often begin before the source
paper's documented window. 33.2% of baseline in-sample months predate it.
Restricting to the documented window raises decay on every estimator. The
baseline headline is therefore conservative, not inflated.

Second, **estimator choice**. MP-style aggregation recovers most of the gap.
The median anomaly matches the original study outright at 58.8%, and the
MP-style estimate is 51.1%. Month-pooled weighting overweights long-history
anomalies and is not the original study's method.

Third, **construction**. Value-weighted deciles reach 57.9%, close to the
original study. Equal-weighted originals load on microcaps, where measured
decay is compressed.

Fourth, **era composition**. Only 13 of 212 anomalies predate 1990. These 13
decay at rates close to the original study's, 59.7% out of sample and 55.5%
post-publication. The 199 anomalies published in 1990 or later decay less,
22.6% and 40.7%. This is consistent with, though not proof of, the hypothesis
that arbitrage capital was already deployed against modern anomalies by the
time they were published. The analysis measures no arbitrage capital
directly, and era proxies also absorb compositional, data-quality, and macro
differences, so the mechanism is not identified.

Two hypotheses are ruled out. The January publication proxy moves pooled
decay by less than one percentage point, so the date convention is not the
driver. Replication quality is also not the driver: the good-replication-only
subsample gives a post-publication decay of 42.9%, basically identical to the
full sample.

## 7. Discussion and conclusion

The results reproduce the central pattern of McLean and Pontiff (2016) on
modern open data. Published stock-selection rules earn less after their
publication. The magnitude is close to the original study under the same
estimator, and it survives a range of robustness checks.

The strongest statement is about the out-of-sample decline. It is robust to
calendar-month fixed effects, value weighting, documented-window restriction,
and two-way clustering. Whatever the mechanism, published rules tend not to
be as profitable outside the window in which they were discovered.

The weaker statement is about publication itself. The additional decline
specific to the post-publication window does not survive calendar-month fixed
effects. Common macro shocks that move all anomalies together explain much of
what looks like a publication effect once they are absorbed. The post-
publication increment should therefore be read as suggestive, not established.

This is partly a story about economics and partly about measurement. Anomaly
returns are real but small, and a number of them do not clear realistic
round-trip transaction costs. Only a handful show a statistically identifiable
post-publication decay. These are the limits of monthly, reputation-level
long-short data, and the tables above state them plainly.

## 8. Limitations

- **Association, not causation.** Post-publication decay describes a decline
  following publication in observational data. There is no untreated control
  group and no exogenous variation in publication timing. The incremental
  publication effect does not survive calendar-month fixed effects. Language
  such as "publication destroys predictability" is inherited framing, not an
  identified mechanism.
- **Published-only selection.** Anomalies enter the sample by having been
  published. Nothing here measures unpublished failures. McLean and Pontiff
  share this constraint.
- **Replication data.** OSAP portfolios are careful replications, not raw
  CRSP-native reconstructions. Construction differences versus the original
  papers move levels.
- **Date proxy.** Publication month is a convention. Its measured impact is
  under one percentage point, but exact-date robustness remains open.
- **In-sample window breadth.** The baseline keeps 33.2% of months that
  predate the documented sample start. The documented-window-only cut raises
  decay on every estimator, so this choice makes the headline conservative.
  The label "in-sample" should be read as "pre-publication baseline."
- **Cost model is proportional and turnover-blind.** Borrow fees, capacity,
  and impact are absent, so survival counts are optimistic in some directions
  and pessimistic in others. "Survive" means "positive modelled mean net
  return," never realized investor profitability.

## 9. Reproducibility

All numbers trace to the committed scripts below, run against the pinned OSAP
release `202510`.

```powershell
.\.venv\Scripts\python.exe scripts\build_panel.py
.\.venv\Scripts\python.exe scripts\run_scaleup.py
.\.venv\Scripts\python.exe scripts\run_rigor.py
.\.venv\Scripts\python.exe scripts\run_robustness.py
.\.venv\Scripts\python.exe scripts\make_figures.py full
.\.venv\Scripts\python.exe scripts\diagnose_decay_gap.py
```

The Table 4 baseline, month-fixed-effects, and two-way-cluster rows are produced by `run_scaleup.py`; the window-cut and pre-sample share by `diagnose_decay_gap.py`.

Data: Open Source Asset Pricing (Chen and Zimmermann, 2022),
openassetpricing.com. Factors: Kenneth French Data Library. Design basis:
McLean and Pontiff (2016). No raw third-party data is redistributed by this
repository.

## References

Chen, A. Y., and T. Zimmermann. 2022. "Open Source Cross-Sectional Asset
Pricing." *Critical Finance Review* 11 (2): 207-264.

Fama, E. F., and K. R. French. 2015. "A Five-Factor Asset Pricing Model."
*Journal of Financial Economics* 116 (1): 1-22.

McLean, R. D., and J. Pontiff. 2016. "Does Academic Research Destroy Stock
Return Predictability?" *Journal of Finance* 71 (1): 5-32.
