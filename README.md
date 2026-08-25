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

---

## 2. Data

Main Data Sources:

- [Open Source Asset Pricing](https://www.openassetpricing.com/) (OSAP, Chen & Zimmermann). Pre-computed monthly long-short portfolio returns for 200+ published predictors, each traced to its source paper with sample periods. Primary data source.
- [JKP Global Factor Data](https://jkpfactors.com/) (Jensen, Kelly & Pedersen). 150+ factors across 90+ countries. Their paper *Is There a Replication Crisis in Finance?* (2023) is the natural counterpoint to cite.
- Kenneth French Data Library. Free, authoritative factor and sorted-portfolio returns, pulled directly with `pandas_datareader`. Good cross-check on the well-known factors.

---

## 3. Methodology pipeline

**Stage 1: assemble the anomaly panel.** Pull monthly long-short returns for around 30 anomalies to start, scaling toward 100+. For each one record the return series, the original sample window, and the publication year. OSAP documents these dates; otherwise take them from the source paper.

**Stage 2: classify regimes per anomaly.** Tag every month as in-sample, post-sample-pre-publication, or post-publication. This per-anomaly event structure is the core of the design.

**Stage 3: the McLean-Pontiff panel regression.** Pool all anomalies and estimate:

> r_it = α + β₁ * PostSampleᵢₜ + β₂ * PostPublicationᵢₜ + (anomaly fixed effects) + εᵢₜ

β₁ scaled by the in-sample mean gives the statistical-bias decay, about 26% in MP. β₂ gives the additional publication decay, out to about 58%. Cluster standard errors by month, and optionally by anomaly. Use `linearmodels.PanelOLS`, which does fixed effects and clustered SEs correctly, where `statsmodels` makes both painful.

**Stage 4: the event-time decay curve.** Re-index every anomaly's return series in event time relative to its own publication date, month 0 being publication, then average across anomalies. One curve centered on publication. This is the figure the whole paper hangs on.

**Stage 5: cross-sectional test.** Interact PostPublication with anomaly characteristics such as in-sample return magnitude, liquidity, and arbitrage-cost proxies. This tests MP's deeper claim, that the most profitable and cheapest-to-arbitrage anomalies decay the most.

---

### References
- McLean & Pontiff (2016), *Does Academic Research Destroy Stock Return Predictability?*, J. Finance.
- Chen & Zimmermann (2022), *Open Source Cross-Sectional Asset Pricing*, Critical Finance Review.
- Jensen, Kelly & Pedersen (2023), *Is There a Replication Crisis in Finance?*, J. Finance.
- Harvey, Liu & Zhu (2016), *…and the Cross-Section of Expected Returns*, RFS.
- Hou, Xue & Zhang (2020), *Replicating Anomalies*, RFS.
- Novy-Marx & Velikov (2016), *A Taxonomy of Anomalies and Their Trading Costs*, RFS.
- Bailey & López de Prado (2014), *The Deflated Sharpe Ratio*.

---

## 4. Repo structure
```
anomaly-decay/
  data/
    raw/             # downloaded OSAP / JKP / French files
    processed/       # cleaned panel
  src/anomalydecay/
    __init__.py
    data.py          # pull + cache OSAP / JKP / French
    panel.py         # assemble anomaly panel, regime classification
    regressions.py   # PanelOLS spec, cross-sectional tests
    costs.py         # transaction-cost overlay
    stats.py         # multiple-testing, deflated Sharpe, half-lives
    plots.py         # event-time curve, half-life dist, survival count
  notebooks/
    01_reproduce_mp.ipynb
    02_extensions.ipynb
  report/            # main findings
  README.md
  pyproject.toml
```

## 5. Tech stack
pandas, numpy · `linearmodels` (PanelOLS, clustered SEs) · `statsmodels` (Newey-West, factor regressions) · `pandas_datareader` (French data) · matplotlib/seaborn. Scripts run the raw → processed → results pipeline; notebooks carry the narrative.

## 6. Roadmap / milestones
- **P0:** pull OSAP and French, then reproduce one anomaly's in-sample mean return against its source paper as a sanity check.
- **P1:** assemble the full panel, 30-100 anomalies, plus regime classification.
- **P2:** the MP panel regression and the event-time figure. Aim for the qualitative pattern.
- **P3:** rigor layer: multiple testing, costs, factor controls.
- **P4:** implement extensions.
- **P5:** write the report, make the figures, publish the blog post.

## 7. Pitfalls that sink it
- Plotting returns with no regime structure or econometrics behind them
- Skipping the multiple-testing correction (the fatal irony)
- Ignoring transaction costs
- Mishandling the publication-date split, which introduces look-ahead
- Treating this as a coding project instead of a research note
- Claiming an exact match to MP's numbers
- Ignoring publication selection: you only observe anomalies that got published. Name that limitation before a reviewer does it for you.

---

