"""CS-808 Lecture 10 — Interactive Streamlit Data Product Wrapper (Islamabad AQI Alert).

Run from Lecture 10 root:
    streamlit run app.py
"""
from __future__ import annotations

import joblib
import pandas as pd
import streamlit as st

from src.config import BUNDLE_PATH, EXPERIMENTS_CSV, HIGH_PM25_THRESHOLD_UG_M3
from src.predict import predict_single

st.set_page_config(page_title="Islamabad Next-Day AQI Alert", layout="wide")
st.title("Islamabad Next-Day High-PM2.5 Alert System")
st.caption("CS-808 Lecture 10 Reference Data Product · Leakage-Safe Pipeline + Input Validation + System Card")

if not BUNDLE_PATH.exists():
    st.error("Missing model artifact `outputs/aqi_bundle.joblib`. Run `python -m src.prepare && python -m src.train` first.")
    st.stop()

bundle = joblib.load(BUNDLE_PATH)
m = bundle["metrics"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Deployed Model", bundle["model_name"])
c2.metric("Val-Selected Threshold", f"{bundle['threshold']:.3f}")
c3.metric("2025 Test PR-AUC", f"{m['test_pr_auc']:.3f}")
c4.metric("Single-Row Latency", f"{m['latency_ms']:.2f} ms")

tab_pred, tab_exp, tab_card = st.tabs(["Live Forecast & Validation", "Experiment Log", "System Card"])

with tab_pred:
    st.subheader("Enter Yesterday's Observed Air-Quality & Weather Readings")
    col1, col2, col3 = st.columns(3)
    with col1:
        pm25_missing = st.checkbox("Yesterday's EPA PM2.5 sensor offline?", value=False)
        pm25_lag1 = None if pm25_missing else st.number_input("PM2.5 lag-1 (ug/m3)", min_value=-50.0, max_value=800.0, value=82.0)
        pm25_roll3 = st.number_input("PM2.5 3-day rolling mean", min_value=-50.0, max_value=800.0, value=76.0)
        pm25_roll7 = st.number_input("PM2.5 7-day rolling mean", min_value=-50.0, max_value=800.0, value=68.0)
    with col2:
        no2_lag1 = st.number_input("NO2 lag-1 (ug/m3)", min_value=-20.0, max_value=500.0, value=32.0)
        temp_c = st.number_input("Mean Temperature (C)", min_value=-30.0, max_value=80.0, value=14.0)
        rh_pct = st.number_input("Relative Humidity (%)", min_value=-10.0, max_value=120.0, value=68.0)
    with col3:
        wind_kmh = st.number_input("Mean Wind Speed (km/h)", min_value=-10.0, max_value=200.0, value=7.0)
        pressure_hpa = st.number_input("Pressure (hPa)", min_value=900.0, max_value=1100.0, value=1016.0)
        rain_mm = st.number_input("Rainfall (mm)", min_value=-5.0, max_value=600.0, value=0.0)
        season = st.selectbox("Season", ["winter", "spring", "monsoon", "post_monsoon"])

    if st.button("Predict Next-Day High-PM2.5 Alert", type="primary"):
        payload = {
            "pm25_lag1": pm25_lag1, "pm25_roll3": pm25_roll3, "pm25_roll7": pm25_roll7,
            "no2_lag1": no2_lag1, "temp_c": temp_c, "rh_pct": rh_pct, "wind_kmh": wind_kmh,
            "pressure_hpa": pressure_hpa, "rain_mm": rain_mm,
            "pm25_lag1_missing": 1 if pm25_missing else 0, "season": season,
        }
        res = predict_single(payload)
        if not res["ok"]:
            st.error("Input Validation Failed — Prediction Blocked:")
            for err in res["errors"]:
                st.write(f"- {err}")
        else:
            if res["warnings"]:
                for w in res["warnings"]:
                    st.warning(w)
            st.metric("Predicted Probability (PM2.5 >= 55.5)", f"{res['probability_high_pm25']:.1%}", delta=res["risk_band"])
            if res["issue_alert"]:
                st.error(f"ACTION: ISSUE PUBLIC HEALTH ALERT (p = {res['probability_high_pm25']:.3f} >= t* = {res['decision_threshold']:.3f})")
            else:
                st.success(f"ACTION: NO ALERT NEEDED (p = {res['probability_high_pm25']:.3f} < t* = {res['decision_threshold']:.3f})")
            st.json(res)

with tab_exp:
    st.subheader("Structured Experiment Log (`outputs/experiments.csv`)")
    if EXPERIMENTS_CSV.exists():
        st.dataframe(pd.read_csv(EXPERIMENTS_CSV), use_container_width=True)

with tab_card:
    st.markdown(f"""
    ### System Card Summary
    - **Task:** Predict whether tomorrow's daily Islamabad EPA PM2.5 meets or exceeds **{HIGH_PM25_THRESHOLD_UG_M3} ug/m3**.
    - **Split Policy:** Strictly chronological — Train `<= 2023`, Validation `2024` (threshold selection only), Test `2025`.
    - **Cost Policy:** Missing an unhealthy-air day costs **5x** a false alarm (`C_FN = 500`, `C_FP = 100`).
    - **Data Fingerprint:** `{bundle['data_sha256']}` · **Artifact Size:** `{BUNDLE_PATH.stat().st_size / 1024:.1f} KB`.
    - **Known Failure Modes:** Multi-day EPA sensor outages (`pm25_lag1_missing = 1`), extreme dust storms, and post-2025 emission regime shifts.
    """)
