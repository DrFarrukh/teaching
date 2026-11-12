# CS-808 Lecture 7 — Exploratory data analysis as a quality and decision tool

**Week 7 · about 110 minutes teaching + 10 minutes buffer · instructor-led**

The lesson reuses the synthetic **Northline Water Utility** case from Lecture 6 but at a new grain:
one row per asset per day. It does not re-teach SQL or pandas syntax. It asks what must be true
before a predictive model is trusted.

## Central question

**What should be understood about the data before a predictive model is trusted?**

## Outcomes

Students should be able to:

- state the observation unit, key and denominator before computing a percentage;
- distinguish a failure event from a label-positive asset-day;
- report location, spread, quantiles and skew, and choose a log scale deliberately;
- recognise sentinel values, structural missingness and informative missingness;
- interpret a relationship at the pooled, between-unit and within-unit level;
- explain why a pooled correlation can hide a threshold or manufacture a confounder;
- attach a denominator and a Wilson interval to a subgroup estimate;
- distinguish a real time trend from a synchronized instrument change;
- identify target leakage from the column's data-origin;
- separate an exploratory finding from a confirmatory check;
- write a two-page EDA memo with evidence, decisions, risks and limits.

## Teaching sequence

| Minutes | Slides | Notebook cells | Block |
|---:|---|---|---|
| 0–5 | 1–2 | 1–2 | Opening; from SQL to judgment |
| 5–12 | 3–4 | 3–4 | Six-question contract; one asset-day |
| 12–24 | 5–6 | 6–8 | Denominator, duplicates, event versus label |
| 24–36 | 7–10 | 10–13 | Shape, sentinels, anomalies, missingness |
| 36–50 | 11–14 | 15–18 | Relationship, threshold, confounding |
| 50–62 | 15–16 | 20–21 | Site rates and small denominators |
| 62–76 | 17–18 | 23–24 | Time, calibration and control group |
| 76–88 | 19–22 | 26–27, 29 | Leakage and held-out confirmation |
| 88–98 | 23–25 | 31–33 | Decision log, memo, plot discipline |
| 98–110 | 26–30 | — | Limits, reproducibility, audit and exit |
| 110–120 | — | — | Buffer and questions |

Pacing is an instructor estimate; the lesson has not been classroom-piloted.

## Live build

Start from the deduplicated asset-day frame and build an audit, not a model:

1. reconcile 17,526 raw rows to 17,520 asset-days and six copies;
2. separate 88 failure events from 602 label-positive rows;
3. audit sentinels, offline telemetry and structural missingness;
4. inspect distribution shape, correlation and the vibration threshold;
5. stratify pressure by asset and site, and attach intervals;
6. diagnose the 2026-04-01 calibration step with a control group;
7. remove two post-outcome columns;
8. test the 3.5 mm/s threshold on held-out sites;
9. record nine decisions and write the two-page memo.

## Inputs and outputs

**Inputs:** four synthetic CSVs and one build manifest, hash-checked. No network access.

**Outputs:** deduplicated `analysis_frame.csv`, site and asset summaries, a ten-row plot log,
nine findings, a two-page memo, run record, 30-slide deck, executed notebook and 20 slide assets.

## Expected numerical results

- 17,526 raw rows = 17,520 asset-days + 6 copies.
- 88 failure days; 602 label-positive asset-days; 3.44% prevalence.
- 614 offline asset-days; 4.89% future failure versus 3.38% online.
- 14 vibration sentinels at 99.9; 8 temperature sentinels at -999.
- Repair cost: median $6,581, mean $7,429, p90 $13,118, skew 2.06 (n = 88).
- Vibration: 2.1–2.2% below 3.5 mm/s; 4.8–5.0% at 3.5–4.5.
- Pressure terciles: 1.6% / 2.9% / 5.8%, mean ages 17 / 25 / 31.
- Correlations: pooled +0.09, between assets +0.60, within assets −0.04.
- Sites: S05 6.30% [5.48, 7.24]; S06 1.44% [1.07, 1.94].
- Asset share: S05 8/8 [67.6, 100]; S06 5/8 [30.6, 86.3].
- Calibration group B vibration: 3.11 → 3.79 mm/s on 2026-04-01.
- Leakage: 602/602 positives have a future code; 0/16,918 negatives do.
- Holdout: discovery 3.7% vs 2.5%; holdout 5.7% vs 2.9%.

These are fixture-specific results, not live constants.

## Scope boundary

This lesson does not fit a model, tune a classifier, benchmark pandas against Polars or DuckDB,
estimate a maintenance effect, or deliver a dashboard. It does not claim that pressure, vibration,
site or calibration causes failure. Assignment work builds on the same evidence standard: explicit
denominator, explicit exclusions, interval or uncertainty, and a decision.

## Teaching files

- `PPTX_RUN_SHEET.md`: 110-minute slide and notebook run sheet.
- `lecture_7_v3.ipynb`: executed notebook with saved outputs.
- `EDA_REFERENCE.md`: printable six-question checklist and formulas.
- `DATA_DICTIONARY.md`: fields, grain, keys, label, leakage and limits.
- `INSTRUCTOR_NOTES.md`: board plan, expected answers and common errors.
