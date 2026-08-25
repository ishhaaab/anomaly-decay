# Research Note Handoff

The final deliverable is a 5-10 page research note, not a software-only
milestone. Write it only after replacing the publication-year proxy with
verified dates or clearly labelling the proxy in every table and figure.

## Required sections

1. Abstract and research question.
2. McLean-Pontiff design and differences from this implementation.
3. Data, OSAP release/vintage, anomaly selection, and return units.
4. Regime definitions and publication-date limitations.
5. Pooled panel results and event-time figure.
6. Rigor results: BH correction, cost assumption, factor controls, and
   weighting/microcap checks.
7. Chosen extension and results.
8. Limitations, including publication-selection bias and replicated rather than
   raw data.

## Figures

- Event-time return curve with the number of contributing anomalies.
- Half-life distribution, excluding non-identifiable fits.
- Gross versus modelled net positive-survival count across the explicit cost grid.

## Reproducibility

Run from the repository root with the virtual-environment interpreter:

```powershell
.\.venv\Scripts\python.exe scripts\build_panel.py
.\.venv\Scripts\python.exe scripts\run_rigor.py
```

Generated data are ignored by Git. Keep the source manifests and summary JSON
files when archiving a run.

## Locked interpretation order

The gross-return pooled analysis answers the original question first. The
extensions are presented in this order: half-life distribution, modelled
net-of-cost survival under assumed trading frictions, then an optional JKP
international comparison. Net-of-cost results are not actual investor returns.

## Data attribution

Credit OSAP (Chen and Zimmermann), Ken French's Data Library, and, if used,
JKP (Jensen, Kelly, and Pedersen). Link to each official source. JKP raw data
must remain local and must not be committed or redistributed. Include the JKP
CC BY-NC 4.0 license link and indicate changes in any public derivative.
