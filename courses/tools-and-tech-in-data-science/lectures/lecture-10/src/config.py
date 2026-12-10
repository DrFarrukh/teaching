"""Single source of truth for paths, data contract bounds, splits, and costs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUTS_DIR = ROOT / "outputs"
FIGURES_DIR = OUTPUTS_DIR / "figures"

EPA_RAW_PATH = DATA_DIR / "epa_daily.csv"
WEATHER_RAW_PATH = DATA_DIR / "meteostat_daily_weather.csv"
FEATURES_PATH = OUTPUTS_DIR / "features.parquet"
BUNDLE_PATH = OUTPUTS_DIR / "aqi_bundle.joblib"
EXPERIMENTS_JSONL = OUTPUTS_DIR / "experiments.jsonl"
EXPERIMENTS_CSV = OUTPUTS_DIR / "experiments.csv"
RESULTS_JSON = OUTPUTS_DIR / "results.json"

DATE_COL = "date"
TARGET_COL = "high_pm25_next_day"
HIGH_PM25_THRESHOLD_UG_M3 = 55.5  # US EPA Unhealthy-for-Sensitive-Groups / High alert cutoff

# Chronological split cutoffs (strictly time-ordered, zero leakage)
TRAIN_END_YEAR = 2023
VAL_YEAR = 2024
TEST_MIN_YEAR = 2025

# Asymmetric decision costs (PKR/USD units: missing a high-pollution alert costs 5x a false alarm)
COST_FN = 500.0
COST_FP = 100.0
RANDOM_SEED = 20261210

NUMERIC_FEATURES = [
    "pm25_lag1",
    "pm25_roll3",
    "pm25_roll7",
    "no2_lag1",
    "temp_c",
    "rh_pct",
    "wind_kmh",
    "pressure_hpa",
    "rain_mm",
    "pm25_lag1_missing",
]
CATEGORICAL_FEATURES = ["season"]
ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# Physical & schema bounds enforced by prepare.py, pytest, and CLI/Streamlit validators
VALID_BOUNDS = {
    "pm25_lag1": (0.0, 600.0),
    "pm25_roll3": (0.0, 600.0),
    "pm25_roll7": (0.0, 600.0),
    "no2_lag1": (0.0, 400.0),
    "temp_c": (-15.0, 55.0),
    "rh_pct": (0.0, 100.0),
    "wind_kmh": (0.0, 150.0),
    "pressure_hpa": (950.0, 1060.0),
    "rain_mm": (0.0, 500.0),
    "pm25_lag1_missing": (0.0, 1.0),
}
ALLOWED_SEASONS = {"winter", "spring", "monsoon", "post_monsoon"}
