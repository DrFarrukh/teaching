# System Card — Islamabad Next-Day High-PM2.5 Alert System

## 1. Intended Use & Scope
- **Decision supported:** Issue a next-day public health / outdoor-activity advisory when Islamabad daily PM2.5 is likely to reach or exceed `55.5 ug/m3`.
- **Non-use / Out of scope:** Not validated for other Pakistani cities (Lahore, Karachi), hourly emergency sirens, or clinical diagnosis.

## 2. Architecture & Provenance
- **Pipeline:** Single serialized `scikit-learn` `Pipeline` (`ColumnTransformer` median imputation + optional scaling + `OneHotEncoder(handle_unknown="ignore")` + classifier) saved in `outputs/aqi_bundle.joblib`.
- **Chronological Evaluation:** Train `<= 2023`, Validation `2024` (model & cost-threshold selection), Untouched Test `2025`.
- **Asymmetric Cost Policy:** Missing a high-pollution day (`C_FN = 500`) is weighted `5x` higher than a false alarm (`C_FP = 100`).
- **Provenance:** Every run logs `data_sha256`, `git_commit`, hyperparameters, threshold, validation/test metrics, latency (ms), and serialized size (KB) into `outputs/experiments.jsonl` and `outputs/experiments.csv`.

## 3. Known Failure Modes & Guardrails
1. **Multi-day EPA sensor outages:** When `pm25_lag1_missing = 1`, lag-1 falls back to training median and weather cues; the CLI/UI surfaces an explicit missing-sensor warning.
2. **Corrupt / out-of-range inputs:** Impossible negative PM2.5 or `temp_c = 99` are rejected *before* inference by `validate_record()` rather than producing silent nonsense probabilities.
3. **Seasonal & multi-year drift:** Winter smog spikes differ sharply from monsoon baseline; re-check calibration and false-negative rate quarterly.

## 4. Monitoring Triggers (When to Retrain / Halt)
- **Data drift trigger:** EPA missingness rate > 20% over a rolling 14-day window, or `pm25_lag1` median shifts > 30% vs. same season in training.
- **Performance trigger:** Rolling 30-day recall on observed high-PM2.5 days drops below `0.75`, or false-alarm rate exceeds `0.40`.
- **Schema trigger:** Any automated `pytest` failure blocks artifact promotion.
