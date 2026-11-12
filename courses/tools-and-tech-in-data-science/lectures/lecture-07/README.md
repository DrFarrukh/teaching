# Lecture 7 · EDA as a quality and decision tool

**What must be understood before a predictive model is trusted · Week 7 · about 110 minutes**

The case is **Northline Water Utility**, the clearly labelled **synthetic** utility introduced in Lecture 6. This extract changes the grain to **one row per asset per day**: 48 assets, six sites, 365 days, operating measurements, a seven-day failure label and two post-outcome audit columns. The data are synthetic; the audit discipline is real.

> **Central question:** what should be understood about the data before a predictive model is trusted?

## Start here

| File | Use |
|---|---|
| [PowerPoint slides](outputs/CS808_Lecture_07_EDA_Quality_Decision_V3.pptx) · [PDF](outputs/CS808_Lecture_07_EDA_Quality_Decision_V3.pdf) | 30-slide teaching deck with speaker notes |
| [Executed notebook](lecture_7_v3.ipynb) · [Open in Colab](https://colab.research.google.com/github/DrFarrukh/teaching/blob/main/courses/tools-and-tech-in-data-science/lectures/lecture-07/lecture_7_v3.ipynb) | 34 cells, 23 code, saved outputs |
| [PPTX run sheet](PPTX_RUN_SHEET.md) | 110-minute timing, slide-to-cell switches and expected results |
| [Lecture plan](LECTURE_PLAN.md) | Outcomes, sequence and scope |
| [Data dictionary](DATA_DICTIONARY.md) | Fields, grain, label, leakage, sentinels and limits |
| [EDA reference](EDA_REFERENCE.md) | Printable six-question checklist, Wilson interval and memo template |

For local use, install `requirements.txt`, launch Jupyter from this folder, and run the notebook cells in order. The notebook needs `pandas`, `numpy`, `matplotlib`, `nbformat` and `nbclient`. It uses no network; every input is hash-checked against `data/build_manifest.json`.

## Verified results

| Result | Value |
|---|---:|
| Assets / sites / days | 48 / 6 / 365 |
| Raw rows | 17,526 |
| Unique asset-days | 17,520 |
| Duplicate copies | 6 |
| Failure days | 88 |
| Label-positive asset-days | 602 |
| Prevalence | 3.44% |
| Offline asset-days | 614 |
| Vibration sentinels | 14 |
| Temperature sentinels | 8 |
| Repair-cost median / mean | $6,581 / $7,429 |
| Repair-cost p90 / skew | $13,118 / 2.06 |
| Vibration below / above 3.5 mm/s | 2.1–2.2% / 4.8–5.0% |
| Pressure tercile failure rates | 1.6% / 2.9% / 5.8% |
| Pressure correlation: pooled / between / within | +0.09 / +0.60 / −0.04 |
| S05 / S06 asset-day failure rate | 6.30% / 1.44% |
| S05 / S06 asset-share interval | [67.6, 100] / [30.6, 86.3] |
| Calibration group B vibration before / after | 3.11 / 3.79 mm/s |
| Leakage positives / negatives | 602/602 / 0/16,918 |
| Holdout threshold: below / above | 2.9% / 5.7% |
| Diagnostic plots | 10 |
| Slide assets | 20 |

**Accounting assertion:** \(17{,}526 = 17{,}520 + 6\).  
**Label assertion:** 88 failure days produce 602 forward-looking positive labels. These are fixture-specific results, not live constants.

## Package contents

| Path | Purpose |
|---|---|
| `data/` | Synthetic CSVs and build manifest |
| `outputs/v3/` | Analysis frame, summaries, plot log, findings, memo and run record |
| `outputs/v3_figures/` | Slide assets and manifests |
| `lecture_7_v3.ipynb` | Executed teaching notebook with saved outputs |
| `eda_charts.py` | Shared diagnostic chart functions used by the notebook |
| `outputs/CS808_Lecture_07_EDA_Quality_Decision_V3.pptx` | Teaching deck |
| `outputs/CS808_Lecture_07_EDA_Quality_Decision_V3.pdf` | PDF backup |

## Scope and limits

- The fixture is **synthetic**. It is not a real utility, customer or personal dataset.
- The label is a **seven-day look-ahead**, not a causal outcome.
- The 2026-04-01 calibration step is a measurement event; the true failure hazard is unchanged.
- `next_failure_code` and `repair_hours_next_7d` are post-outcome fields and must be removed.
- The lesson does not fit a model, estimate a maintenance effect, compare pandas/Polars/DuckDB, or deliver a dashboard.
- Week 8 uses the memo as evidence for the project data card and risk register.
- This lesson follows the current Week 7 teaching plan (EDA). It supersedes the older Lecture 6 bridge that described Week 7 as a pandas/Polars/DuckDB benchmark; that benchmark is not part of the current Week 7 block.
