# CS-808 Lecture 10 — Automated Testing, Experiment Tracking & Data Product Packaging

**Course:** CS-808 Tools and Techniques in Data Science (MS AI / DS — PNEC-NUST)  
**Date:** Thursday, 10 December 2026 (Week 14 — Last Teaching Lecture)  
**Duration:** 115–120 minutes  
**Central Question:** *Why does a 0.95 PR-AUC notebook still fail a peer audit or break on Day 1 — and how do automated tests, structured provenance logs, and a validated `joblib` data product prevent silent failures?*

## Learning Outcomes
By the end of Lecture 10, students can:
1. Refactor an exploratory notebook into a deterministic, testable `src/` package (`config.py`, `prepare.py`, `train.py`, `predict.py`) with zero hardcoded paths or hidden cell state.
2. Write fast `pytest` suites covering all 4 ML testing layers: schema/primary key, physical domain bounds, chronological & future-lag leakage, and serialized artifact/API edge cases (`NaN`, unseen categories, corrupt inputs).
3. Log structured experiment provenance (`data_sha256`, `git_commit`, hyperparameters, val-only threshold, metrics, latency, model size) in plain JSONL/CSV without heavy infrastructure.
4. Serialize a complete `scikit-learn` `Pipeline` + operating threshold + metadata in one `joblib` bundle and wrap it behind a shared input-validation gate for both CLI and Streamlit.
5. Author a defensible `DATA_CONTRACT.md` and `SYSTEM_CARD.md` with explicit non-use boundaries, known failure modes, and quantitative drift/performance monitoring triggers.

## Audited Key Numbers (`outputs/results.json`, Islamabad EPA + Meteostat)
- **Dataset:** `2,540` daily rows (`2018-05-17` to `2026-08-31`), overall High-PM2.5 ($\ge 55.5\,\mu\text{g/m}^3$) rate = `20.5%`.
- **Chronological Split:** Train (`<=2023`): `1,759` rows · Val (`2024`): `181` rows · Test (`2025+`): `600` rows.
- **Cost Policy:** $C_{FN} = 500$, $C_{FP} = 100$ (missing a high-pollution alert costs $5\times$ a false alarm).
- **Experiment Leaderboard (`outputs/experiments.csv`):**
  - `baseline_majority`: Test PR-AUC `0.288`, Test Cost = `144.17/day`, size `1.5 KB`, latency `3.6 ms`.
  - `logreg_l2`: Val PR-AUC `0.954`, Test PR-AUC **`0.948`**, $t^*=0.20$, Test Cost `33.50 -> 17.50/day`, size **`2.2 KB`**, latency **`4.3 ms`**.
  - **`rf_depth8` (Selected by lowest `val_cost=3.31`):** Val PR-AUC `0.990`, Test PR-AUC `0.945`, $t^*=0.19$, Test Recall **`97.1%`**, Test Cost **`31.00 -> 11.67/day`** (`-62%`), size `245.3 KB`, latency `10.8 ms`.
  - `hgb_tuned`: Val PR-AUC `0.987`, Test PR-AUC `0.944`, $t^*=0.11$, Test Cost `34.33 -> 13.67/day`, size `55.5 KB`, latency `7.2 ms`.
- **Automated Verification:** `pytest -v` passes **8/8 tests in 1.59 s**; mutation audit catches **4/4 injected silent defects** (duplicate date, `-999` sentinel, `shift(-1)` future leak, corrupt API input).
