"""Automated verification suite (schema, leakage, and serialized pipeline smoke tests).

Run from repo root:
    pytest
"""
import joblib
import numpy as np
import pandas as pd

from src.config import ALL_FEATURES, BUNDLE_PATH, DATE_COL, FEATURES_PATH, TARGET_COL, VALID_BOUNDS
from src.train import chronological_split


def test_prepared_schema_and_primary_key():
    assert FEATURES_PATH.exists(), "Run `python src/prepare.py` before pytest."
    df = pd.read_parquet(FEATURES_PATH)
    for col in [DATE_COL, TARGET_COL, *ALL_FEATURES]:
        assert col in df.columns, f"Missing required column: {col}"
    assert df[DATE_COL].is_unique, "Primary key `date` contains duplicates!"
    assert set(df[TARGET_COL].dropna().unique()).issubset({0, 1}), "Target must be binary {0, 1}."


def test_no_sentinel_values_or_out_of_bounds():
    df = pd.read_parquet(FEATURES_PATH)
    for col, (lo, hi) in VALID_BOUNDS.items():
        non_null = df[col].dropna()
        assert (non_null >= lo).all() and (non_null <= hi).all(), f"{col} violates bounds [{lo}, {hi}]!"


def test_chronological_split_has_zero_leakage():
    df = pd.read_parquet(FEATURES_PATH)
    train_df, val_df, test_df = chronological_split(df)
    assert len(train_df) > 0 and len(val_df) > 0 and len(test_df) > 0
    assert train_df[DATE_COL].max() < val_df[DATE_COL].min()
    assert val_df[DATE_COL].max() < test_df[DATE_COL].min()


def test_serialized_bundle_scores_valid_and_missing_inputs():
    assert BUNDLE_PATH.exists(), "Run `python src/train.py` before pytest."
    bundle = joblib.load(BUNDLE_PATH)
    pipe = bundle["pipeline"]

    sample = pd.DataFrame(
        [
            {"sensor_value": 55.0, "sensor_lag1": 50.0, "sensor_roll3": 52.0, "temp_c": 22.0, "sensor_missing": 0, "region": "north"},
            {"sensor_value": np.nan, "sensor_lag1": np.nan, "sensor_roll3": 48.0, "temp_c": np.nan, "sensor_missing": 1, "region": "unseen_region"},
        ]
    )
    probs = pipe.predict_proba(sample)[:, 1]
    assert probs.shape == (2,)
    assert np.isfinite(probs).all()
    assert ((probs >= 0.0) & (probs <= 1.0)).all()


def test_threshold_is_valid_probability():
    bundle = joblib.load(BUNDLE_PATH)
    assert 0.0 < float(bundle["threshold"]) < 1.0
