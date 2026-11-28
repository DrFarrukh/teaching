# CS-808 Lecture 8 — Classical ML as Engineering

**Week 12 · ~110–120 minutes teaching + 10 minutes buffer · Implementation-first (no ML theory derivations)**

Students are studying ML theory in parallel. This lecture focuses strictly on **ML engineering**: building identical, auditable feature pipelines in both `pandas` and `DuckDB SQL`, feeding both into one leakage-safe `scikit-learn` `ColumnTransformer` + `Pipeline`, matching validation splits to the data grain, tuning unequal-cost thresholds strictly on validation data, uncovering real subgroup drift, and packaging the complete pipeline with `joblib`.

## Central question

> **Can a `scikit-learn` pipeline beat our 1-line Lecture 7 rule without leakage—and how do we engineer it so it handles unseen inputs cleanly and reproduces end to end?**

## Learning outcomes

By the end of Lecture 8, students can:
1. Construct identical, gap-aware temporal feature matrices from raw CSV/DuckDB tables in both `pandas` and `DuckDB SQL` and verify cross-engine equivalence (`max_abs_diff < 1e-12`).
2. Diagnose and quantify five silent ML notebook bugs: target leakage, random time-series splitting, pre-split scaling/imputation, silent `fillna(0)`, and manual `pd.get_dummies()` production crashes.
3. Choose and verify grain-matched splits: chronological Train/Val/Test, expanding `TimeSeriesSplit`, and `GroupKFold` (for multi-subject/sensor projects).
4. Build one unified `ColumnTransformer` + `Pipeline`, benchmark baselines (`DummyClassifier` and a custom `BaseEstimator` domain rule) alongside linear and tree models under identical preprocessing, and benchmark both predictive accuracy and wall-clock runtime.
5. Tune decision thresholds strictly on Validation under asymmetric costs (3:1 FN:FP), run a seasonal subgroup drift audit, and serialize a self-contained `.joblib` bundle powering a CLI and Week-14 Streamlit preview.

## Teaching sequence (60 slides · 19 executed notebook cells)

| Minutes | Slides | Notebook Cells | Section |
|---:|---|---|---|
| 0–10 | 1–5 | Cell 1 | Opening, shifted W12–W15 roadmap, Theory vs. CS-808, architecture, SHA-256 setup |
| 10–30 | 6–15 | Cells 2–6 | Section 1: Parallel `pandas` vs. `DuckDB SQL` feature prep, equivalence assertion, calendar-spine gap trap |
| 30–46 | 16–21 | Cell 7 | Section 2: 5-Bug Flawed ML Notebook Autopsy + 5 core guardrails |
| 46–60 | 22–28 | Cells 8–9 | Section 3: Chronological Train/Val/Test, expanding `TimeSeriesSplit`, and `GroupKFold` |
| 60–88 | 29–43 | Cells 10–14 | Section 4: `ColumnTransformer` + `Pipeline`, custom rule baseline, dual scoring (`pandas` vs. `SQL`), runtime/scaling, 5-fold CV |
| 88–112 | 44–58 | Cells 15–19 | Section 5: 3:1 cost-aware thresholding, confusion matrices, 2025–2026 spring/monsoon drift, permutation importance, `joblib` + CLI/Streamlit preview |
| 112–120 | 59–60 | — | Project repo checkpoint (W13) + 5-question exit check + Week 13 bridge |

## Audited real-data results (Islamabad Pak-EPA + Airport Weather, 2018–2026)

- **Cohort:** 3,029 calendar days · 2,539 labelled days · 489 missing PM2.5 days · 970 positives (38.2%).
- **Cross-engine equivalence (`pandas` vs. `DuckDB SQL`):** `max_abs_diff = 5.68e-14` on all 2,539 × 26 cells; identical NaN masks; `max_prob_delta = 7.88e-6`; all Test AUC/PR/F1/Recall/Precision identical to 4 decimal places.
- **Prep runtime (1×):** `pandas = 13.9 ms` vs. `DuckDB SQL = 27.8 ms` (while `RandomForest` fit = `501.5 ms`). In-memory multi-station scaling (1×–100×, 255k rows): `54.0 ms` vs. `59.8 ms`.
- **Chronological splits:** Train 2018–2022 (`n=1,394`, 32.3% pos) · Val 2023 (`n=365`, 26.8% pos) · Test 2024–2026 (`n=780`, 54.1% pos).
- **Autopsy:** Reference RF AUC `0.9188` vs. Bug 1 Target Leakage `1.0000`, Bug 2 Random Split `0.9570`, Bug 3 Pre-Split LogReg `0.9110` (vs. reference LogReg `0.8816`), Bug 4 zero-fill drops raw PM2.5 mean `39.51 → 33.13 µg/m³`.
- **Cost-aware thresholding (3×FN + 1×FP):** Default `t=0.50` loses to L7 Rule (`RF: 348`, `HGB: 339` vs. `Rule: 266`). Validation-tuned `t*` wins decisively (`RF @ 0.22: Cost 226`, `HGB @ 0.12: Cost 224` vs. `Rule: 266`), cutting RF missed haze days from **107 → 40**.
- **Real subgroup drift discovery:** 2024–2026 Spring prevalence surged `7.0% → 27.1%` and Monsoon `9.1% → 31.5%`, causing 100 of 107 default-threshold FNs; `t*=0.22` lifts Monsoon F1 `0.265 → 0.636` and Spring F1 `0.462 → 0.619`.
- **Artifact:** `outputs/islamabad_aqi_pipeline.joblib` (2.6 MB) scores messy 1-row payloads with 5 missing fields cleanly via both `predict_cli.py` and `app_preview_streamlit.py`.
