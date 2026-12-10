"""Automated verification suite for the Islamabad AQI data product (8 tests).

Run from Lecture 10 root:
    pytest -v
"""
import json

import joblib
import numpy as np
import pandas as pd

from src.config import (
    ALL_FEATURES,
    BUNDLE_PATH,
    DATE_COL,
    EXPERIMENTS_CSV,
    EXPERIMENTS_JSONL,
    FEATURES_PATH,
    TARGET_COL,
    VALID_BOUNDS,
)
from src.predict import predict_single, validate_record
from src.train import chronological_split


def test_01_schema_and_primary_key():
    assert FEATURES_PATH.exists(), "Run `python -m src.prepare` before pytest."
    df = pd.read_parquet(FEATURES_PATH)
    for col in [DATE_COL, TARGET_COL, *ALL_FEATURES]:
        assert col in df.columns, f"Missing required column: {col}"
    assert df[DATE_COL].is_unique, "Primary key `date` contains duplicates!"
    assert df[DATE_COL].is_monotonic_increasing, "Feature table must be chronologically sorted!"
    assert set(df[TARGET_COL].dropna().unique()).issubset({0, 1}), "Target must be binary {0, 1}."


def test_02_valid_bounds_and_no_sentinels():
    df = pd.read_parquet(FEATURES_PATH)
    for col, (lo, hi) in VALID_BOUNDS.items():
        nn = df[col].dropna()
        assert (nn >= lo).all() and (nn <= hi).all(), f"{col} violates bounds [{lo}, {hi}]!"


def test_03_chronological_split_zero_leakage():
    df = pd.read_parquet(FEATURES_PATH)
    train_df, val_df, test_df = chronological_split(df)
    assert len(train_df) > 100 and len(val_df) > 50 and len(test_df) > 50
    assert train_df[DATE_COL].max() < val_df[DATE_COL].min(), "Train leaks into Val!"
    assert val_df[DATE_COL].max() < test_df[DATE_COL].min(), "Val leaks into Test!"


def test_04_no_future_leakage_in_lag_features():
    df = pd.read_parquet(FEATURES_PATH)
    # On consecutive calendar days (gap == 1 day), pm25_lag1 MUST equal yesterday's pm25_today
    diffs = df[DATE_COL].diff().dt.days
    consec = df.index[diffs == 1]
    assert len(consec) > 500
    prev_pm25 = df["pm25_today"].shift(1).loc[consec]
    lag1 = df["pm25_lag1"].loc[consec]
    valid = prev_pm25.notna() & lag1.notna()
    assert np.allclose(lag1[valid], prev_pm25[valid], atol=1e-6), "pm25_lag1 does not match t-1!"


def test_05_serialized_pipeline_handles_valid_missing_and_unseen():
    assert BUNDLE_PATH.exists(), "Run `python -m src.train` before pytest."
    bundle = joblib.load(BUNDLE_PATH)
    pipe = bundle["pipeline"]
    assert 0.0 < float(bundle["threshold"]) < 1.0

    batch = pd.DataFrame(
        [
            {
                "pm25_lag1": 92.0, "pm25_roll3": 85.0, "pm25_roll7": 78.0, "no2_lag1": 34.0,
                "temp_c": 13.0, "rh_pct": 70.0, "wind_kmh": 7.0, "pressure_hpa": 1016.0,
                "rain_mm": 0.0, "pm25_lag1_missing": 0, "season": "winter",
            },
            {
                "pm25_lag1": np.nan, "pm25_roll3": np.nan, "pm25_roll7": 45.0, "no2_lag1": np.nan,
                "temp_c": np.nan, "rh_pct": np.nan, "wind_kmh": np.nan, "pressure_hpa": np.nan,
                "rain_mm": np.nan, "pm25_lag1_missing": 1, "season": "unknown_microseason",
            },
        ]
    )
    probs = pipe.predict_proba(batch)[:, 1]
    assert probs.shape == (2,)
    assert np.isfinite(probs).all()
    assert ((probs >= 0.0) & (probs <= 1.0)).all()


def test_06_experiment_log_has_provenance_and_metrics():
    assert EXPERIMENTS_JSONL.exists() and EXPERIMENTS_CSV.exists()
    runs = [json.loads(line) for line in EXPERIMENTS_JSONL.read_text().splitlines() if line.strip()]
    assert len(runs) >= 3
    required_keys = {"run_id", "model_name", "data_sha256", "git_commit", "threshold", "val_cost", "test_pr_auc", "latency_ms", "model_size_kb"}
    for r in runs:
        assert required_keys.issubset(r.keys()), f"Missing provenance keys in {r.get('model_name')}"


def test_07_cli_validator_rejects_bad_schema_gracefully():
    bad_payload = {
        "pm25_lag1": -999.0,  # impossible negative sentinel!
        "pm25_roll3": 50.0,
        "pm25_roll7": 50.0,
        "no2_lag1": 20.0,
        "temp_c": 99.0,  # impossible temperature!
        "rh_pct": 55.0,
        "wind_kmh": 10.0,
        "pressure_hpa": 1012.0,
        "rain_mm": 0.0,
        "pm25_lag1_missing": 0,
        "season": "winter",
    }
    cleaned, errors, _ = validate_record(bad_payload)
    assert cleaned is None and len(errors) == 2
    res = predict_single(bad_payload)
    assert res["ok"] is False and len(res["errors"]) == 2


def test_08_latency_and_model_size_budget():
    bundle = joblib.load(BUNDLE_PATH)
    size_mb = BUNDLE_PATH.stat().st_size / (1024 * 1024)
    assert size_mb < 10.0, f"Serialized bundle too large: {size_mb:.2f} MB"
    good_payload = {
        "pm25_lag1": 75.0, "pm25_roll3": 70.0, "pm25_roll7": 62.0, "no2_lag1": 28.0,
        "temp_c": 16.0, "rh_pct": 64.0, "wind_kmh": 8.0, "pressure_hpa": 1015.0,
        "rain_mm": 0.0, "pm25_lag1_missing": 0, "season": "winter",
    }
    res = predict_single(good_payload)
    assert res["ok"] is True
    assert res["latency_ms"] < 100.0, f"Single-row latency too slow: {res['latency_ms']} ms"
