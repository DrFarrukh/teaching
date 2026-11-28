#!/usr/bin/env python3
"""Zero-dependency CLI wrapper around Lecture 8's saved scikit-learn Pipeline.

Demonstrates how a serialized Pipeline (.joblib) scores a single day's forecast
with zero notebook dependency — previewing Week 14 data-product packaging.

Example:
    /home/qureshi/ds/bin/python predict_cli.py --pm25 42.5 --lag1 38.0 --temp 14.2 --season winter
"""
from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DEFAULT_BUNDLE = HERE / "outputs" / "islamabad_aqi_pipeline.joblib"


def main() -> None:
    p = argparse.ArgumentParser(description="Islamabad Next-Day Unhealthy PM2.5 Forecast CLI")
    p.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    p.add_argument("--pm25", type=float, required=True, help="Today's PM2.5 (ug/m3)")
    p.add_argument("--lag1", type=float, default=np.nan, help="Yesterday's PM2.5 (optional)")
    p.add_argument("--roll7", type=float, default=np.nan, help="7-day rolling mean PM2.5 (optional)")
    p.add_argument("--temp", type=float, default=np.nan, help="Airport mean temp C (optional)")
    p.add_argument("--rh", type=float, default=np.nan, help="Airport relative humidity %% (optional)")
    p.add_argument("--wind", type=float, default=np.nan, help="Airport wind mean km/h (optional)")
    p.add_argument("--season", choices=["winter", "spring", "monsoon", "autumn"], required=True)
    p.add_argument("--weekend", action="store_true", help="Flag if today is Sat/Sun")
    args = p.parse_args()

    bundle = joblib.load(args.bundle)
    row = {col: np.nan for col in bundle["feature_cols"]}
    row.update({
        "pm25_ug_m3": args.pm25,
        "pm25_lag1": args.lag1,
        "pm25_delta_1d": (args.pm25 - args.lag1) if not np.isnan(args.lag1) else np.nan,
        "pm25_roll3_mean": np.nanmean([args.pm25, args.lag1]) if not np.isnan(args.lag1) else args.pm25,
        "pm25_roll7_mean": args.roll7 if not np.isnan(args.roll7) else args.pm25,
        "pm25_obs_7d": 7 if not np.isnan(args.roll7) else 1,
        "temp_mean": args.temp,
        "rh_mean": args.rh,
        "wind_mean": args.wind,
        "pm25_missing_today": 0,
        "rain_observed": 0,
        "is_weekend": int(args.weekend),
        "season": args.season,
    })
    X_one = pd.DataFrame([row])[bundle["feature_cols"]]
    prob = float(bundle["pipeline"].predict_proba(X_one)[0, 1])
    t_star = float(bundle["threshold"])
    decision = "UNHEALTHY ALERT (PM2.5 >= 35 expected)" if prob >= t_star else "NORMAL"

    print(f"Model     : {bundle['model_name']} (trained {bundle['train_window']})")
    print(f"Threshold : {t_star:.2f} (3:1 FN:FP validation-tuned policy)")
    print(f"Input     : PM2.5={args.pm25:.1f} ug/m3, season={args.season}, temp={args.temp}")
    print(f"Forecast  : P(unhealthy tomorrow) = {prob:.3f}  ->  {decision}")


if __name__ == "__main__":
    main()
