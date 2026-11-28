"""Shared configuration, relative paths, and schema constants for the CS-808 starter."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
RAW_FILE = RAW_DIR / "sample_daily.csv"
OUT_DIR = ROOT / "outputs"
FEATURES_PATH = OUT_DIR / "features.parquet"
RECON_PATH = OUT_DIR / "prep_reconciliation.json"
BUNDLE_PATH = OUT_DIR / "model_bundle.joblib"
LOG_PATH = OUT_DIR / "experiment_log.json"
TEST_PREDS_PATH = OUT_DIR / "test_predictions.parquet"

SEED = 42
TARGET_COL = "target_alert"
DATE_COL = "date"
GROUP_COL = "region"

NUM_FEATURES = ["sensor_value", "sensor_lag1", "sensor_roll3", "temp_c", "sensor_missing"]
CAT_FEATURES = ["region"]
ALL_FEATURES = NUM_FEATURES + CAT_FEATURES

# Chronological split fractions (replace with explicit cutoff dates for your real data)
TRAIN_FRAC = 0.60
VAL_FRAC = 0.20

# Physical validity bounds checked by tests and Tab 4 UI
VALID_BOUNDS = {
    "sensor_value": (0.0, 500.0),
    "temp_c": (-20.0, 55.0),
}
