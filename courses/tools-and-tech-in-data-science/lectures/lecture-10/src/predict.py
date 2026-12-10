"""Production CLI wrapper with strict schema validation & graceful error handling.

Examples:
    python -m src.predict --pm25-lag1 92 --pm25-roll3 84 --pm25-roll7 76 --no2-lag1 35 --temp-c 12 --rh-pct 72 --wind-kmh 6 --pressure-hpa 1016 --rain-mm 0 --season winter
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.config import ALLOWED_SEASONS, ALL_FEATURES, BUNDLE_PATH, NUMERIC_FEATURES, VALID_BOUNDS


def validate_record(record: dict[str, Any]) -> tuple[dict[str, Any] | None, list[str], list[str]]:
    """Validate a single prediction payload.

    Returns (cleaned_record_or_None, errors, warnings).
    Errors reject impossible/corrupt inputs; warnings flag missingness or unseen categories.
    """
    errors: list[str] = []
    warnings: list[str] = []
    cleaned: dict[str, Any] = {}

    for feat in ALL_FEATURES:
        if feat not in record:
            errors.append(f"Missing required field: '{feat}'")
            continue
        val = record[feat]
        if feat in NUMERIC_FEATURES:
            if val is None or (isinstance(val, float) and np.isnan(val)) or val == "":
                cleaned[feat] = np.nan
                warnings.append(f"'{feat}' is missing (will be median-imputed inside Pipeline)")
            else:
                try:
                    num = float(val)
                except (TypeError, ValueError):
                    errors.append(f"'{feat}' must be numeric, got {val!r}")
                    continue
                if not np.isfinite(num):
                    errors.append(f"'{feat}' must be finite, got {val!r}")
                    continue
                lo, hi = VALID_BOUNDS[feat]
                if not (lo <= num <= hi):
                    errors.append(f"'{feat}'={num} violates physical bounds [{lo}, {hi}]")
                    continue
                cleaned[feat] = num
        else:
            sval = str(val).strip().lower() if val is not None else ""
            if sval not in ALLOWED_SEASONS:
                warnings.append(f"Unseen season '{sval}' (OneHotEncoder will safely zero-encode)")
            cleaned[feat] = sval if sval else "winter"

    if errors:
        return None, errors, warnings
    return cleaned, [], warnings


def predict_single(record: dict[str, Any], bundle_path=BUNDLE_PATH) -> dict[str, Any]:
    cleaned, errors, warnings = validate_record(record)
    if errors:
        return {"ok": False, "errors": errors, "warnings": warnings}

    bundle = joblib.load(bundle_path)
    pipe = bundle["pipeline"]
    thr = float(bundle["threshold"])

    row_df = pd.DataFrame([cleaned])[ALL_FEATURES]
    t0 = time.perf_counter()
    prob = float(pipe.predict_proba(row_df)[0, 1])
    lat_ms = round((time.perf_counter() - t0) * 1000.0, 3)

    alert = prob >= thr
    risk_band = "HIGH ALERT" if alert else ("MODERATE WATCH" if prob >= 0.5 * thr else "LOW RISK")
    return {
        "ok": True,
        "model_name": bundle["model_name"],
        "data_sha256": bundle["data_sha256"],
        "probability_high_pm25": round(prob, 4),
        "decision_threshold": thr,
        "issue_alert": bool(alert),
        "risk_band": risk_band,
        "latency_ms": lat_ms,
        "warnings": warnings,
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Islamabad Next-Day High-PM2.5 Alert CLI")
    p.add_argument("--pm25-lag1", type=float, default=None)
    p.add_argument("--pm25-roll3", type=float, default=None)
    p.add_argument("--pm25-roll7", type=float, default=None)
    p.add_argument("--no2-lag1", type=float, default=None)
    p.add_argument("--temp-c", type=float, default=None)
    p.add_argument("--rh-pct", type=float, default=None)
    p.add_argument("--wind-kmh", type=float, default=None)
    p.add_argument("--pressure-hpa", type=float, default=None)
    p.add_argument("--rain-mm", type=float, default=0.0)
    p.add_argument("--season", type=str, default="winter")
    args = p.parse_args()

    payload = {
        "pm25_lag1": args.pm25_lag1,
        "pm25_roll3": args.pm25_roll3,
        "pm25_roll7": args.pm25_roll7,
        "no2_lag1": args.no2_lag1,
        "temp_c": args.temp_c,
        "rh_pct": args.rh_pct,
        "wind_kmh": args.wind_kmh,
        "pressure_hpa": args.pressure_hpa,
        "rain_mm": args.rain_mm,
        "pm25_lag1_missing": 1 if args.pm25_lag1 is None else 0,
        "season": args.season,
    }
    res = predict_single(payload)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["ok"] else 2)


if __name__ == "__main__":
    main()
