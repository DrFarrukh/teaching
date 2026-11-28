"""Stage 4: 4-Tab Interactive Streamlit Dashboard (CS-808 Project Starter).

Launch locally from repo root:
    streamlit run app.py
"""
from __future__ import annotations

import json

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score

from src.config import (
    BUNDLE_PATH,
    DATE_COL,
    FEATURES_PATH,
    LOG_PATH,
    RECON_PATH,
    TARGET_COL,
    TEST_PREDS_PATH,
    VALID_BOUNDS,
)

st.set_page_config(page_title="CS-808 Data Product Dashboard", layout="wide")
st.title("CS-808 End-to-End Pipeline & Decision Dashboard")
st.caption("Locally reproducible starter template — replace with your team's dataset, pipeline, and System Card.")


@st.cache_data
def load_artifacts():
    df = pd.read_parquet(FEATURES_PATH)
    recon = json.loads(RECON_PATH.read_text(encoding="utf-8"))
    exp_log = json.loads(LOG_PATH.read_text(encoding="utf-8"))
    test_preds = pd.read_parquet(TEST_PREDS_PATH)
    return df, recon, exp_log, test_preds


@st.cache_resource
def load_bundle():
    return joblib.load(BUNDLE_PATH)


if not (FEATURES_PATH.exists() and BUNDLE_PATH.exists() and LOG_PATH.exists()):
    st.error("Artifacts not found. Run `python src/prepare.py && python src/train.py` first.")
    st.stop()

df, recon, exp_log, test_preds = load_artifacts()
bundle = load_bundle()

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "1. Data Health & Provenance",
        "2. Interactive EDA",
        "3. Model & Decision Lab",
        "4. Live Scoring (What-If)",
    ]
)

with tab1:
    st.subheader("Data Provenance & Contract Health")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Raw Rows", recon["raw_rows"])
    c2.metric("Prepared Rows", recon["prepared_rows"])
    c3.metric("Dropped (No Target)", recon["dropped_rows"])
    c4.metric("Missing / Sentinel Sensor", recon["sensor_missing_count"])

    st.markdown(f"**Date coverage:** `{recon['date_min']}` to `{recon['date_max']}` · **Data hash:** `{exp_log['data_hash']}`")
    miss = df.isna().mean().mul(100).round(2).rename("missing_pct").reset_index().rename(columns={"index": "column"})
    st.dataframe(miss, use_container_width=True)

with tab2:
    st.subheader("Interactive Exploratory Analysis")
    regions = sorted(df["region"].dropna().unique().tolist())
    selected_regions = st.multiselect("Filter by region", regions, default=regions)
    sub = df[df["region"].isin(selected_regions)].copy()

    st.caption(f"Showing N = {len(sub)} rows ({len(sub) / max(len(df), 1):.1%} of prepared dataset).")
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot(sub[DATE_COL], sub["sensor_value"], marker="o", markersize=2.5, linewidth=1.2)
    ax.set_ylabel("Sensor Reading")
    ax.set_xlabel("Date")
    ax.set_title("Prepared Sensor Series (Sentinels Set to NaN)")
    ax.grid(alpha=0.25)
    st.pyplot(fig)

with tab3:
    st.subheader("Baseline vs. Pipeline & Interactive Threshold Lab")
    rows = []
    for name, m in exp_log["metrics"].items():
        rows.append(
            {
                "Model": name,
                "Val PR-AUC": round(m["val"]["pr_auc"], 3),
                "Test PR-AUC": round(m["test"]["pr_auc"], 3),
                "Test ROC-AUC": round(m["test"]["roc_auc"], 3),
                "Frozen t*": m["threshold"],
                "Test F1": round(m["test"]["f1"], 3),
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

    t_ui = st.slider(
        "Explore operating threshold on held-out test predictions",
        min_value=0.05,
        max_value=0.95,
        value=float(bundle["threshold"]),
        step=0.05,
    )
    y_true = test_preds[TARGET_COL].to_numpy()
    y_hat = (test_preds["pred_prob"].to_numpy() >= t_ui).astype(int)
    cm = confusion_matrix(y_true, y_hat, labels=[0, 1])

    m1, m2, m3 = st.columns(3)
    m1.metric("Precision", f"{precision_score(y_true, y_hat, zero_division=0):.3f}")
    m2.metric("Recall", f"{recall_score(y_true, y_hat, zero_division=0):.3f}")
    m3.metric("F1 Score", f"{f1_score(y_true, y_hat, zero_division=0):.3f}")
    st.write("Confusion Matrix (rows = true `[0, 1]`, cols = predicted `[0, 1]`):")
    st.dataframe(pd.DataFrame(cm, index=["True 0", "True 1"], columns=["Pred 0", "Pred 1"]))

    st.markdown("**Subgroup Error Audit (by Region)**")
    sg = test_preds.assign(pred=y_hat).groupby("region").apply(
        lambda g: pd.Series(
            {
                "n": len(g),
                "positive_rate": round(g[TARGET_COL].mean(), 3),
                "recall": round(recall_score(g[TARGET_COL], g["pred"], zero_division=0), 3),
                "precision": round(precision_score(g[TARGET_COL], g["pred"], zero_division=0), 3),
            }
        ),
        include_groups=False,
    )
    st.dataframe(sg, use_container_width=True)

with tab4:
    st.subheader("Live Scoring Using Serialized `model_bundle.joblib`")
    st.caption(f"Loaded model: `{bundle['model_name']}` · Frozen threshold `t* = {bundle['threshold']}`")

    with st.form("live_form"):
        col_a, col_b = st.columns(2)
        sensor_val = col_a.number_input("Current sensor value", value=60.0)
        sensor_lag1 = col_a.number_input("Previous-day sensor value (lag 1)", value=55.0)
        sensor_roll3 = col_a.number_input("3-day rolling mean", value=57.0)
        temp_c = col_b.number_input("Temperature (°C)", value=21.0)
        region = col_b.selectbox("Region", ["north", "south", "central"])
        sensor_missing = col_b.checkbox("Current sensor reading missing?", value=False)
        submitted = st.form_submit_button("Predict Alert Risk")

    if submitted:
        lo_s, hi_s = VALID_BOUNDS["sensor_value"]
        lo_t, hi_t = VALID_BOUNDS["temp_c"]
        if not sensor_missing and not (lo_s <= sensor_val <= hi_s):
            st.warning(f"Sensor value {sensor_val} is outside Data Contract bounds [{lo_s}, {hi_s}].")
        if not (lo_t <= temp_c <= hi_t):
            st.warning(f"Temperature {temp_c} °C is outside Data Contract bounds [{lo_t}, {hi_t}].")

        X_new = pd.DataFrame(
            [
                {
                    "sensor_value": np.nan if sensor_missing else float(sensor_val),
                    "sensor_lag1": float(sensor_lag1),
                    "sensor_roll3": float(sensor_roll3),
                    "temp_c": float(temp_c),
                    "sensor_missing": int(sensor_missing),
                    "region": region,
                }
            ]
        )
        prob = float(bundle["pipeline"].predict_proba(X_new)[0, 1])
        decision = "ALERT" if prob >= bundle["threshold"] else "NORMAL"
        st.success(f"Predicted probability: **{prob:.3f}** → Decision: **{decision}** (threshold `{bundle['threshold']}`)")
        st.info("Scope caveat: Demo starter model on synthetic data. Replace with your team's System Card caveats.")
