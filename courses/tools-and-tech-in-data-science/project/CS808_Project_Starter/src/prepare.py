"""Stage 1: Reproducible data preparation (DuckDB SQL + pandas -> Parquet).

Run from repo root:
    python src/prepare.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import duckdb
import numpy as np
import pandas as pd

from src.config import DATE_COL, FEATURES_PATH, OUT_DIR, RAW_DIR, RAW_FILE, RECON_PATH, SEED


def _ensure_demo_raw_data() -> None:
    """Create a tiny synthetic CSV if none exists so the starter runs out of the box.

    Replace data/raw/sample_daily.csv with your team's real raw dataset.
    """
    if RAW_FILE.exists():
        return
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    dates = pd.date_range("2025-01-01", periods=180, freq="D")
    regions = rng.choice(["north", "south", "central"], size=len(dates))
    base = 45.0 + 25.0 * np.sin(np.linspace(0, 4 * np.pi, len(dates))) + rng.normal(0, 12, len(dates))
    sensor = np.clip(base, 5.0, 180.0).round(2)
    temp = (20.0 + 10.0 * np.cos(np.linspace(0, 2 * np.pi, len(dates))) + rng.normal(0, 3, len(dates))).round(2)

    # Inject a few realistic sentinel values (-999) and missing readings
    sensor_raw = sensor.astype(object)
    sensor_raw[[10, 42, 95]] = -999.0
    sensor_raw[[25, 77]] = np.nan

    # Tomorrow's alert depends strictly on lagged/current dynamics + noise
    next_day = np.roll(sensor, -1)
    target = (next_day >= 65.0).astype(float)
    target[-1] = np.nan  # last day has no tomorrow label

    pd.DataFrame(
        {
            "date": dates.strftime("%Y-%m-%d"),
            "region": regions,
            "sensor_value": sensor_raw,
            "temp_c": temp,
            "target_alert": target,
        }
    ).to_csv(RAW_FILE, index=False)


def run_prepare() -> pd.DataFrame:
    _ensure_demo_raw_data()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(RAW_FILE)
    raw_rows = int(len(raw_df))

    # DuckDB SQL feature engineering with explicit sentinel -> NULL handling & past-only lags
    con = duckdb.connect()
    con.register("raw_tbl", raw_df)
    prepared = con.execute(
        """
        WITH cleaned AS (
            SELECT
                CAST(date AS DATE) AS date,
                CAST(region AS VARCHAR) AS region,
                CASE
                    WHEN sensor_value IS NULL OR sensor_value < 0 THEN NULL
                    ELSE CAST(sensor_value AS DOUBLE)
                END AS sensor_value,
                CAST(temp_c AS DOUBLE) AS temp_c,
                CAST(target_alert AS INTEGER) AS target_alert
            FROM raw_tbl
        ),
        deduped AS (
            SELECT *,
                   ROW_NUMBER() OVER (PARTITION BY date ORDER BY date) AS rn
            FROM cleaned
        ),
        features AS (
            SELECT
                date,
                region,
                sensor_value,
                CASE WHEN sensor_value IS NULL THEN 1 ELSE 0 END AS sensor_missing,
                LAG(sensor_value, 1) OVER (ORDER BY date) AS sensor_lag1,
                AVG(sensor_value) OVER (
                    ORDER BY date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
                ) AS sensor_roll3,
                temp_c,
                target_alert
            FROM deduped
            WHERE rn = 1
        )
        SELECT *
        FROM features
        WHERE target_alert IS NOT NULL
        ORDER BY date
        """
    ).df()
    con.close()

    prepared[DATE_COL] = pd.to_datetime(prepared[DATE_COL])
    prepared.to_parquet(FEATURES_PATH, index=False)

    reconciliation = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_file": str(RAW_FILE.relative_to(RAW_FILE.parent.parent.parent)),
        "raw_rows": raw_rows,
        "prepared_rows": int(len(prepared)),
        "dropped_rows": raw_rows - int(len(prepared)),
        "sensor_missing_count": int(prepared["sensor_missing"].sum()),
        "date_min": prepared[DATE_COL].min().strftime("%Y-%m-%d"),
        "date_max": prepared[DATE_COL].max().strftime("%Y-%m-%d"),
    }
    RECON_PATH.write_text(json.dumps(reconciliation, indent=2), encoding="utf-8")
    print(f"Prepared {len(prepared)} rows -> {FEATURES_PATH}")
    return prepared


if __name__ == "__main__":
    run_prepare()
