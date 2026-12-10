# CS-808 Lecture 10 — Automated Testing, Experiment Tracking & Data Product Packaging

**Final Teaching Lecture (Week 14 · Thursday, 10 December 2026) · 27 Visual-First LaTeX Beamer Slides · Complete Tested Data Product (`src/` + `pytest` + `joblib` + CLI + Streamlit + `SYSTEM_CARD.md`) · 10-Cell Executed Notebook**

Built directly on **Lecture 8's real Islamabad EPA + Meteostat dataset** (`2,540` daily records, `2018-05-17` to `2026-08-31`) to demonstrate the exact architecture required for the **CS-808 Semester Project** (due Friday 11 Dec, 23:59 PKT) and **Week 15 Peer Audit & Viva** (Thursday 17 Dec).

## Quickstart (3 Commands — Peer-Audit Ready!)

```bash
python -m src.prepare          # Raw CSVs -> validated outputs/features.parquet + SHA-256 manifest
python -m src.train            # Time split, 4 models, val-only threshold -> aqi_bundle.joblib + experiments.jsonl/.csv
pytest -v                      # Runs 8 automated schema, bounds, leakage, artifact, CLI & latency tests (~1.6s)
```

### Run the Data Products
```bash
# 1. Validated CLI prediction
python -m src.predict --pm25-lag1 92 --pm25-roll3 84 --pm25-roll7 76 --no2-lag1 35 \
  --temp-c 12 --rh-pct 72 --wind-kmh 6 --pressure-hpa 1016 --rain-mm 0 --season winter

# 2. Interactive Streamlit dashboard
streamlit run app.py
```

## Key Deliverables

| File / Folder | Purpose |
|---|---|
| `outputs/CS808_Lecture_10_Testing_Tracking_Packaging_V3.pdf` | **27-slide LaTeX Beamer PDF** |
| `lecture_10_v3.ipynb` / `lecture_10_live.ipynb` | Executed (10 cells) and clean live-coding notebooks reproducing every check |
| `src/config.py`, `prepare.py`, `train.py`, `predict.py` | Clean modular production pipeline + strict input validation CLI |
| `tests/test_pipeline.py` | 8 automated `pytest` checks (schema, PK, bounds, leakage, NaN/unseen smoke, provenance, CLI validator, latency/size) |
| `app.py` | Thin Streamlit dashboard (Live Forecast, Experiment Leaderboard, System Card) |
| `DATA_CONTRACT.md` & `SYSTEM_CARD.md` | Completed reference data contract and system card with concrete monitoring triggers |
| `outputs/figures/` & `outputs/results.json` | 5 audited 220-DPI figures + verified metrics summary |
| `LECTURE_PLAN.md` | Learning outcomes, audited metrics, and Final Exam blueprint alignment |
