#!/usr/bin/env python3
"""Week 14 Preview: 55-line Streamlit Data Product around Lecture 8's Pipeline.

Demonstrates why saving the COMPLETE scikit-learn Pipeline (imputer + scaler +
encoder + classifier + frozen threshold) makes deployment trivial.

Run (when streamlit is installed):
    streamlit run app_preview_streamlit.py
"""
from __future__ import annotations

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import streamlit as st

BUNDLE_PATH = Path(__file__).resolve().parent / "outputs" / "islamabad_aqi_pipeline.joblib"

st.set_page_config(page_title="Islamabad PM2.5 Next-Day Forecast", layout="centered")
st.title("Islamabad Next-Day Air Quality Alert")
st.caption("CS-808 Lecture 8 Preview · Single urban Pak-EPA monitor + Airport weather (NOT a city-wide health surface)")

@st.cache_resource
def load_bundle():
    return joblib.load(BUNDLE_PATH)

bundle = load_bundle()

c1, c2 = st.columns(2)
pm25_today = c1.number_input("Today's PM2.5 (µg/m³)", min_value=0.0, max_value=400.0, value=42.5, step=1.0)
pm25_lag1 = c2.number_input("Yesterday's PM2.5 (µg/m³)", min_value=0.0, max_value=400.0, value=38.0, step=1.0)
temp_mean = c1.number_input("Airport Mean Temp (°C)", min_value=-5.0, max_value=48.0, value=14.2, step=0.5)
wind_mean = c2.number_input("Airport Wind Speed (km/h)", min_value=0.0, max_value=80.0, value=5.2, step=0.5)
season = c1.selectbox("Season", ["winter", "spring", "monsoon", "autumn"])
is_weekend = c2.checkbox("Weekend (Sat/Sun)", value=False)

if st.button("Score Tomorrow's Risk", type="primary"):
    row = {col: np.nan for col in bundle["feature_cols"]}
    row.update({
        "pm25_ug_m3": pm25_today,
        "pm25_lag1": pm25_lag1,
        "pm25_delta_1d": pm25_today - pm25_lag1,
        "pm25_roll3_mean": (pm25_today + pm25_lag1) / 2.0,
        "pm25_roll7_mean": pm25_today,
        "pm25_obs_7d": 7,
        "temp_mean": temp_mean,
        "wind_mean": wind_mean,
        "pm25_missing_today": 0,
        "rain_observed": 0,
        "is_weekend": int(is_weekend),
        "season": season,
    })
    X_live = pd.DataFrame([row])[bundle["feature_cols"]]
    prob = float(bundle["pipeline"].predict_proba(X_live)[0, 1])
    t_star = float(bundle["threshold"])

    st.metric("P(Unhealthy Tomorrow >= 35 µg/m³)", f"{prob:.1%}", delta=f"Threshold {t_star:.0%}")
    if prob >= t_star:
        st.error(f"ALERT: Forecast exceeds 3:1 cost-tuned threshold ({t_star:.2f}).")
    else:
        st.success(f"NORMAL: Below 3:1 cost-tuned threshold ({t_star:.2f}).")
    st.info(
        f"Model: {bundle['model_name']} | Trained: {bundle['train_window']} | "
        "Caveat: 2025–2026 spring/monsoon drift observed; monitor seasonal recall."
    )
