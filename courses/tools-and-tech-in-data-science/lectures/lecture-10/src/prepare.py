"""Deterministic raw-to-Parquet preparation with calendar spine & schema checks.

Run from Lecture 10 root:
    python -m src.prepare
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    ALL_FEATURES,
    DATE_COL,
    EPA_RAW_PATH,
    FEATURES_PATH,
    HIGH_PM25_THRESHOLD_UG_M3,
    OUTPUTS_DIR,
    TARGET_COL,
    VALID_BOUNDS,
    WEATHER_RAW_PATH,
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def month_to_season(month: int) -> str:
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8, 9):
        return "monsoon"
    return "post_monsoon"


def build_feature_table(
    epa_path: Path = EPA_RAW_PATH,
    weather_path: Path = WEATHER_RAW_PATH,
) -> pd.DataFrame:
    """Build daily Islamabad AQI feature table on a gap-aware calendar spine."""
    epa = pd.read_csv(epa_path)
    epa[DATE_COL] = pd.to_datetime(epa[DATE_COL], errors="raise")
    epa = epa.sort_values(DATE_COL).drop_duplicates(subset=[DATE_COL], keep="last")

    wx = pd.read_csv(weather_path)
    wx[DATE_COL] = pd.to_datetime(wx["Date"], errors="raise")
    wx = wx.sort_values(DATE_COL).drop_duplicates(subset=[DATE_COL], keep="last")

    # 1. Explicit full calendar spine so .shift(1) is ALWAYS 1 calendar day, never across a gap!
    min_date = max(epa[DATE_COL].min(), wx[DATE_COL].min())
    max_date = min(epa[DATE_COL].max(), wx[DATE_COL].max())
    spine = pd.DataFrame({DATE_COL: pd.date_range(min_date, max_date, freq="D")})

    merged = spine.merge(
        epa[[DATE_COL, "pm25_ug_m3", "no2_ug_m3", "epa_temperature_c", "epa_humidity_pct"]],
        on=DATE_COL,
        how="left",
        validate="one_to_one",
    ).merge(
        wx[
            [
                DATE_COL,
                "Meteostat_Temp_Mean",
                "Meteostat_RH_Mean",
                "Meteostat_Wind_Mean",
                "Meteostat_Pressure_Mean",
                "Meteostat_Rain_Total",
            ]
        ],
        on=DATE_COL,
        how="left",
        validate="one_to_one",
    )

    # 2. Quarantine impossible sentinel / out-of-range raw readings -> NaN (never silent zero!)
    for col, (lo, hi) in [
        ("pm25_ug_m3", (0.0, 600.0)),
        ("no2_ug_m3", (0.0, 400.0)),
        ("Meteostat_Temp_Mean", (-15.0, 55.0)),
        ("Meteostat_RH_Mean", (0.0, 100.0)),
        ("Meteostat_Wind_Mean", (0.0, 150.0)),
        ("Meteostat_Pressure_Mean", (950.0, 1060.0)),
        ("Meteostat_Rain_Total", (0.0, 500.0)),
    ]:
        s = pd.to_numeric(merged[col], errors="coerce")
        merged[col] = s.where((s >= lo) & (s <= hi), np.nan)

    # 3. Strictly past-only lag & rolling features (computed BEFORE target alignment)
    merged["pm25_lag1"] = merged["pm25_ug_m3"].shift(1)
    merged["pm25_roll3"] = merged["pm25_ug_m3"].shift(1).rolling(3, min_periods=1).mean()
    merged["pm25_roll7"] = merged["pm25_ug_m3"].shift(1).rolling(7, min_periods=2).mean()
    merged["no2_lag1"] = merged["no2_ug_m3"].shift(1)
    merged["pm25_lag1_missing"] = merged["pm25_lag1"].isna().astype(int)

    # Weather features (previous day weather available at forecast issue time)
    merged["temp_c"] = merged["Meteostat_Temp_Mean"].shift(1)
    merged["rh_pct"] = merged["Meteostat_RH_Mean"].shift(1)
    merged["wind_kmh"] = merged["Meteostat_Wind_Mean"].shift(1)
    merged["pressure_hpa"] = merged["Meteostat_Pressure_Mean"].shift(1)
    merged["rain_mm"] = merged["Meteostat_Rain_Total"].shift(1)
    merged["season"] = merged[DATE_COL].dt.month.map(month_to_season)

    # 4. Next-day alert target: predicting today's PM2.5 >= 55.5 from strictly yesterday's info
    merged[TARGET_COL] = (merged["pm25_ug_m3"] >= HIGH_PM25_THRESHOLD_UG_M3).astype("float")
    merged.loc[merged["pm25_ug_m3"].isna(), TARGET_COL] = np.nan

    # Keep only rows with observed target (label known)
    out = merged.dropna(subset=[TARGET_COL]).copy()
    out[TARGET_COL] = out[TARGET_COL].astype(int)
    out["pm25_today"] = out["pm25_ug_m3"]

    keep_cols = [DATE_COL, TARGET_COL, "pm25_today", *ALL_FEATURES]
    out = out[keep_cols].reset_index(drop=True)

    # Final schema sanity check
    assert out[DATE_COL].is_unique, "Primary key `date` is not unique!"
    for col, (lo, hi) in VALID_BOUNDS.items():
        nn = out[col].dropna()
        assert ((nn >= lo) & (nn <= hi)).all(), f"Bounds check failed for {col}"
    return out


def main() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    df = build_feature_table()
    df.to_parquet(FEATURES_PATH, index=False)

    provenance = {
        "rows": int(len(df)),
        "date_min": str(df[DATE_COL].min().date()),
        "date_max": str(df[DATE_COL].max().date()),
        "positive_rate": round(float(df[TARGET_COL].mean()), 4),
        "epa_sha256": sha256_file(EPA_RAW_PATH),
        "weather_sha256": sha256_file(WEATHER_RAW_PATH),
        "features_sha256": sha256_file(FEATURES_PATH),
    }
    (OUTPUTS_DIR / "prepare_manifest.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(f"Prepared {FEATURES_PATH.name}: {len(df):,} rows ({provenance['date_min']} -> {provenance['date_max']}), pos_rate={provenance['positive_rate']:.3f}")


if __name__ == "__main__":
    main()
