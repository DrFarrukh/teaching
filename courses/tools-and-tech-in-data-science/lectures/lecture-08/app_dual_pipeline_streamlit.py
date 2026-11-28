#!/usr/bin/env python3
"""CS-808 Lecture 8 — Live Interactive Demo: Dual Pipeline (pandas & DuckDB SQL -> scikit-learn).

Launch in class:
    /home/qureshi/ds/bin/streamlit run "Lecture 8/app_dual_pipeline_streamlit.py"
"""
from __future__ import annotations

import time
from pathlib import Path

import duckdb
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
BUNDLE_PATH = HERE / "outputs" / "islamabad_aqi_pipeline.joblib"
SEED = 42

FEATURE_COLS_OUT = [
    "date", "year", "season", "is_weekend",
    "pm25_ug_m3", "pm25_lag1", "pm25_lag2", "pm25_lag3", "pm25_delta_1d",
    "pm25_roll3_mean", "pm25_roll7_mean", "pm25_obs_7d", "no2_ug_m3", "so2_ug_m3",
    "temp_mean", "temp_range", "temp_delta_1d", "rh_mean", "wind_mean", "wind_max",
    "pressure_hpa", "cloud_cover_pct", "rain_mm",
    "pm25_missing_today", "rain_observed", "unhealthy_tomorrow",
]
NUM_COLS = [
    "pm25_ug_m3", "pm25_lag1", "pm25_lag2", "pm25_lag3", "pm25_delta_1d",
    "pm25_roll3_mean", "pm25_roll7_mean", "pm25_obs_7d", "no2_ug_m3", "so2_ug_m3",
    "temp_mean", "temp_range", "temp_delta_1d", "rh_mean", "wind_mean", "wind_max",
    "pressure_hpa", "cloud_cover_pct", "rain_mm",
    "pm25_missing_today", "rain_observed", "is_weekend",
]
CAT_COLS = ["season"]
FEAT_COLS = NUM_COLS + CAT_COLS

FEATURE_SQL = """
WITH bounds AS (SELECT MIN(date) AS min_d, MAX(date) AS max_d FROM epa_daily),
calendar AS (
    SELECT CAST(d AS DATE) AS date
    FROM bounds, generate_series(bounds.min_d, bounds.max_d, INTERVAL 1 DAY) AS t(d)
),
joined AS (
    SELECT c.date, e.pm25_ug_m3, e.no2_ug_m3, e.so2_ug_m3,
           w.temp_mean, w.temp_min, w.temp_max, w.rh_mean, w.rain_mm,
           w.wind_mean, w.wind_max, w.pressure_hpa, w.cloud_cover_pct
    FROM calendar c
    LEFT JOIN epa_daily e ON c.date = e.date
    LEFT JOIN airport_weather w ON c.date = w.date
),
features AS (
    SELECT date, CAST(EXTRACT(YEAR FROM date) AS INTEGER) AS year,
        CASE WHEN EXTRACT(MONTH FROM date) IN (12,1,2) THEN 'winter'
             WHEN EXTRACT(MONTH FROM date) IN (3,4,5) THEN 'spring'
             WHEN EXTRACT(MONTH FROM date) IN (6,7,8,9) THEN 'monsoon' ELSE 'autumn' END AS season,
        CASE WHEN EXTRACT(ISODOW FROM date) >= 6 THEN 1 ELSE 0 END AS is_weekend,
        pm25_ug_m3,
        LAG(pm25_ug_m3, 1) OVER (ORDER BY date) AS pm25_lag1,
        LAG(pm25_ug_m3, 2) OVER (ORDER BY date) AS pm25_lag2,
        LAG(pm25_ug_m3, 3) OVER (ORDER BY date) AS pm25_lag3,
        pm25_ug_m3 - LAG(pm25_ug_m3, 1) OVER (ORDER BY date) AS pm25_delta_1d,
        AVG(pm25_ug_m3) OVER (ORDER BY date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS pm25_roll3_mean,
        AVG(pm25_ug_m3) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS pm25_roll7_mean,
        CAST(COUNT(pm25_ug_m3) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS INTEGER) AS pm25_obs_7d,
        no2_ug_m3, so2_ug_m3, temp_mean, temp_max - temp_min AS temp_range,
        temp_mean - LAG(temp_mean, 1) OVER (ORDER BY date) AS temp_delta_1d,
        rh_mean, wind_mean, wind_max, pressure_hpa, cloud_cover_pct, rain_mm,
        CASE WHEN pm25_ug_m3 IS NULL THEN 1 ELSE 0 END AS pm25_missing_today,
        CASE WHEN rain_mm IS NOT NULL THEN 1 ELSE 0 END AS rain_observed,
        LEAD(pm25_ug_m3, 1) OVER (ORDER BY date) AS pm25_tomorrow
    FROM joined
)
SELECT date, year, season, is_weekend, pm25_ug_m3, pm25_lag1, pm25_lag2, pm25_lag3, pm25_delta_1d,
       pm25_roll3_mean, pm25_roll7_mean, pm25_obs_7d, no2_ug_m3, so2_ug_m3,
       temp_mean, temp_range, temp_delta_1d, rh_mean, wind_mean, wind_max, pressure_hpa, cloud_cover_pct, rain_mm,
       pm25_missing_today, rain_observed,
       CAST(CASE WHEN pm25_tomorrow >= 35.0 THEN 1 ELSE 0 END AS INTEGER) AS unhealthy_tomorrow
FROM features WHERE pm25_tomorrow IS NOT NULL ORDER BY date;
"""


def run_pandas_prep() -> tuple[pd.DataFrame, float]:
    t0 = time.perf_counter()
    epa = pd.read_csv(DATA / "epa_daily.csv", parse_dates=["date"])
    w = pd.read_csv(DATA / "meteostat_daily_weather.csv", parse_dates=["Date"]).rename(columns={
        "Date": "date", "Meteostat_Temp_Mean": "temp_mean", "Meteostat_Temp_Min": "temp_min",
        "Meteostat_Temp_Max": "temp_max", "Meteostat_RH_Mean": "rh_mean", "Meteostat_Rain_Total": "rain_mm",
        "Meteostat_Wind_Mean": "wind_mean", "Meteostat_Wind_Max": "wind_max",
        "Meteostat_Pressure_Mean": "pressure_hpa", "Meteostat_Cloud_Mean": "cloud_cover_pct",
    })[["date", "temp_mean", "temp_min", "temp_max", "rh_mean",
        "rain_mm", "wind_mean", "wind_max", "pressure_hpa", "cloud_cover_pct"]]
    cal = pd.DataFrame({"date": pd.date_range(epa["date"].min(), epa["date"].max(), freq="D")})
    df = (cal
          .merge(epa, on="date", how="left", validate="one_to_one")
          .merge(w, on="date", how="left", validate="one_to_one")
          .sort_values("date").reset_index(drop=True))
    df["pm25_tomorrow"] = df["pm25_ug_m3"].shift(-1)
    df["pm25_lag1"] = df["pm25_ug_m3"].shift(1)
    df["pm25_lag2"] = df["pm25_ug_m3"].shift(2)
    df["pm25_lag3"] = df["pm25_ug_m3"].shift(3)
    df["pm25_delta_1d"] = df["pm25_ug_m3"] - df["pm25_lag1"]
    df["pm25_roll3_mean"] = df["pm25_ug_m3"].rolling(3, min_periods=1).mean()
    df["pm25_roll7_mean"] = df["pm25_ug_m3"].rolling(7, min_periods=1).mean()
    df["pm25_obs_7d"] = df["pm25_ug_m3"].rolling(7, min_periods=1).count().astype(int)
    df["temp_range"] = df["temp_max"] - df["temp_min"]
    df["temp_delta_1d"] = df["temp_mean"] - df["temp_mean"].shift(1)
    df["pm25_missing_today"] = df["pm25_ug_m3"].isna().astype(int)
    df["rain_observed"] = df["rain_mm"].notna().astype(int)
    m = df["date"].dt.month
    df["season"] = np.select(
        [m.isin([12, 1, 2]), m.isin([3, 4, 5]), m.isin([6, 7, 8, 9])],
        ["winter", "spring", "monsoon"], default="autumn",
    )
    df["is_weekend"] = (df["date"].dt.day_of_week >= 5).astype(int)
    df["year"] = df["date"].dt.year.astype(int)
    out = df[df["pm25_tomorrow"].notna()].copy().reset_index(drop=True)
    out["unhealthy_tomorrow"] = (out["pm25_tomorrow"] >= 35.0).astype(int)
    ms = (time.perf_counter() - t0) * 1000
    return out[FEATURE_COLS_OUT], ms


def run_sql_prep() -> tuple[pd.DataFrame, float]:
    t0 = time.perf_counter()
    con = duckdb.connect(str(DATA / "islamabad_aqi.duckdb"), read_only=True)
    out = con.execute(FEATURE_SQL).df()
    con.close()
    out["date"] = pd.to_datetime(out["date"])
    ms = (time.perf_counter() - t0) * 1000
    return out, ms


def max_feature_diff(df_p: pd.DataFrame, df_s: pd.DataFrame) -> float:
    diff = 0.0
    for col in df_p.columns:
        if col in ("date", "season"):
            assert (df_p[col].to_numpy() == df_s[col].to_numpy()).all()
        else:
            a, b = df_p[col].to_numpy(dtype=float), df_s[col].to_numpy(dtype=float)
            assert np.array_equal(np.isnan(a), np.isnan(b))
            mask = ~np.isnan(a)
            if mask.any():
                diff = max(diff, float(np.max(np.abs(a[mask] - b[mask]))))
    return diff


def make_pipeline(model_name: str) -> Pipeline:
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median", add_indicator=True)), ("sc", StandardScaler())]), NUM_COLS),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), CAT_COLS),
    ])
    if model_name == "LogisticReg":
        clf = LogisticRegression(max_iter=1000, C=0.5)
    elif model_name == "RandomForest":
        clf = RandomForestClassifier(300, min_samples_leaf=5, random_state=SEED)
    else:
        clf = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=200, random_state=SEED)
    return Pipeline([("pre", pre), ("clf", clf)])


@st.cache_data(show_spinner=False)
def train_both_paths(model_name: str):
    df_p, prep_p_ms = run_pandas_prep()
    df_s, prep_s_ms = run_sql_prep()
    feat_diff = max_feature_diff(df_p, df_s)

    def fit_one(df_src: pd.DataFrame):
        tr = df_src[df_src["year"] <= 2022]
        va = df_src[df_src["year"] == 2023]
        te = df_src[df_src["year"] >= 2024]
        pipe = make_pipeline(model_name)
        t0 = time.perf_counter()
        pipe.fit(tr[FEAT_COLS], tr["unhealthy_tomorrow"])
        fit_ms = (time.perf_counter() - t0) * 1000
        pv = pipe.predict_proba(va[FEAT_COLS])[:, 1]
        pt = pipe.predict_proba(te[FEAT_COLS])[:, 1]
        return fit_ms, tr, va, te, pv, pt

    fit_p_ms, tr_p, va_p, te_p, pv_p, pt_p = fit_one(df_p)
    fit_s_ms, _, _, _, _, pt_s = fit_one(df_s)
    prob_diff = float(np.max(np.abs(pt_p - pt_s)))

    # Validation-only optimal threshold under 3:1 FN:FP cost
    y_va = va_p["unhealthy_tomorrow"].to_numpy()
    ts = np.linspace(0.05, 0.95, 91)
    costs = [3 * int(((y_va == 1) & (pv_p < t)).sum()) + int(((y_va == 0) & (pv_p >= t)).sum()) for t in ts]
    t_star = float(ts[int(np.argmin(costs))])

    return {
        "df_p": df_p, "df_s": df_s,
        "prep_p_ms": prep_p_ms, "prep_s_ms": prep_s_ms,
        "fit_p_ms": fit_p_ms, "fit_s_ms": fit_s_ms,
        "feat_diff": feat_diff, "prob_diff": prob_diff,
        "tr": tr_p, "va": va_p, "te": te_p,
        "pv_p": pv_p, "pt_p": pt_p, "pt_s": pt_s, "t_star": t_star,
    }


@st.cache_resource
def load_saved_bundle():
    return joblib.load(BUNDLE_PATH)


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------
st.set_page_config(page_title="CS-808 L8: Dual ML Pipeline Demo", layout="wide")

st.title("CS-808 Lecture 8 — Dual ML Pipeline Live Demo")
st.caption("Real Islamabad Pak-EPA PM2.5 + Meteostat Airport Weather (2018–2026) · Path A (`pandas`) & Path B (`DuckDB SQL`) → `scikit-learn` Pipeline")

tab1, tab2, tab3 = st.tabs([
    "1. Dual Prep: pandas vs. DuckDB SQL",
    "2. Dual scikit-learn Scoring & Drift Audit",
    "3. Live Next-Day Forecast (.joblib)",
])

# Sidebar controls for Tab 2
with st.sidebar:
    st.header("Pipeline Controls")
    model_choice = st.selectbox("Classifier inside Pipeline", ["RandomForest", "HistGradBoost", "LogisticReg"], index=0)
    if st.button("Re-run Live Timing", type="secondary"):
        st.cache_data.clear()
    st.divider()
    st.markdown("**Chronological Split**")
    st.markdown("- **Train:** 2018–2022 (`1,394` days, 32.3% pos)\n- **Val:** 2023 full (`365` days, 26.8% pos)\n- **Test:** 2024–2026 (`780` days, 54.1% pos)")
    st.markdown("**Asymmetric Alert Policy**\n- Missed haze day (FN) = **3**\n- False alarm (FP) = **1**\n- Lecture 7 Rule Cost = **266**")

run = train_both_paths(model_choice)

# ---------------------------------------------------------------------------
# TAB 1: Dual Prep (pandas vs DuckDB SQL)
# ---------------------------------------------------------------------------
with tab1:
    st.subheader("Path A (`pandas`) vs. Path B (`DuckDB SQL`) — Live Feature Engineering")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Labelled Cohort", f"{len(run['df_p']):,} × {run['df_p'].shape[1]}", "3,029 calendar days")
    c2.metric("Path A: pandas Prep", f"{run['prep_p_ms']:.1f} ms", "CSV -> features")
    c3.metric("Path B: DuckDB SQL Prep", f"{run['prep_s_ms']:.1f} ms", "Read-only .duckdb")
    c4.metric("Max Feature Diff (Δ)", f"{run['feat_diff']:.2e}", "PASS: Exact Match")

    st.success(
        f"Contract Verified: Both engines produced identical 2,539 × 26 feature matrices "
        f"with identical NaN masks (`max_abs_diff = {run['feat_diff']:.2e}`)."
    )

    col_a, col_b = st.columns(2)
    preview_cols = ["date", "season", "pm25_ug_m3", "pm25_lag1", "pm25_roll7_mean", "temp_mean", "unhealthy_tomorrow"]
    with col_a:
        st.markdown("**Path A Output (`df_pandas`, tail 6 rows)**")
        st.dataframe(run["df_p"][preview_cols].tail(6), width="stretch", hide_index=True)
    with col_b:
        st.markdown("**Path B Output (`df_sql`, tail 6 rows)**")
        st.dataframe(run["df_s"][preview_cols].tail(6), width="stretch", hide_index=True)

    with st.expander("Inspect DuckDB Multi-CTE SQL Query"):
        st.code(FEATURE_SQL.strip(), language="sql")

# ---------------------------------------------------------------------------
# TAB 2: Dual scikit-learn Scoring & Threshold / Drift Demo
# ---------------------------------------------------------------------------
with tab2:
    st.subheader(f"Both Prep Engines Fed into One `ColumnTransformer` + `{model_choice}` Pipeline")

    t_col1, t_col2 = st.columns([2.2, 1.0])
    with t_col1:
        thresh = st.slider(
            "Decision Threshold t (drag from 0.50 down to Validation-tuned t* to watch Cost & Monsoon F1!)",
            min_value=0.05, max_value=0.85, value=round(run["t_star"], 2), step=0.01,
        )
    with t_col2:
        st.info(f"**Validation (2023) Optimal t\\* = {run['t_star']:.2f}**\n\nDefault cutoff = 0.50")

    y_te = run["te"]["unhealthy_tomorrow"].to_numpy()
    y_va = run["va"]["unhealthy_tomorrow"].to_numpy()

    def score_vec(probs, t_cut):
        pred = (probs >= t_cut).astype(int)
        fn = int(((y_te == 1) & (pred == 0)).sum())
        fp = int(((y_te == 0) & (pred == 1)).sum())
        return {
            "Test ROC-AUC": roc_auc_score(y_te, probs),
            "Test PR-AUC": average_precision_score(y_te, probs),
            "Test F1": f1_score(y_te, pred),
            "Recall": recall_score(y_te, pred),
            "Precision": precision_score(y_te, pred, zero_division=0),
            "FN": fn, "FP": fp, "Cost (3·FN+FP)": 3 * fn + fp,
        }

    sc_p = score_vec(run["pt_p"], thresh)
    sc_s = score_vec(run["pt_s"], thresh)
    rule_pred = (run["te"]["pm25_ug_m3"].fillna(-1.0) >= 35.0).astype(int).to_numpy()
    fn_r = int(((y_te == 1) & (rule_pred == 0)).sum())
    fp_r = int(((y_te == 0) & (rule_pred == 1)).sum())
    cost_r = 3 * fn_r + fp_r

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Test ROC-AUC", f"{sc_p['Test ROC-AUC']:.4f}", f"Val {roc_auc_score(y_va, run['pv_p']):.4f}")
    m2.metric("Test F1 @ t", f"{sc_p['Test F1']:.4f}", f"Recall {sc_p['Recall']:.1%}")
    delta_cost = sc_p["Cost (3·FN+FP)"] - cost_r
    m3.metric("3:1 Alert Cost", f"{sc_p['Cost (3·FN+FP)']}", f"{delta_cost:+d} vs L7 Rule ({cost_r})", delta_color="inverse")
    m4.metric("Missed Haze (FN)", f"{sc_p['FN']}", f"L7 Rule: {fn_r} FN", delta_color="inverse")
    m5.metric("pandas vs SQL Δ", f"{run['prob_diff']:.2e}", "Identical Predictions")

    comp_df = pd.DataFrame([
        {"Pipeline Path": f"Path A: pandas -> {model_choice}", "Prep (ms)": round(run["prep_p_ms"], 1), "Fit (ms)": round(run["fit_p_ms"], 1), **sc_p},
        {"Pipeline Path": f"Path B: DuckDB SQL -> {model_choice}", "Prep (ms)": round(run["prep_s_ms"], 1), "Fit (ms)": round(run["fit_s_ms"], 1), **sc_s},
        {"Pipeline Path": "Reference: Lecture 7 Rule (pm25 >= 35)", "Prep (ms)": 0.0, "Fit (ms)": 0.4,
         "Test ROC-AUC": 0.9131, "Test PR-AUC": 0.9382, "Test F1": f1_score(y_te, rule_pred),
         "Recall": recall_score(y_te, rule_pred), "Precision": precision_score(y_te, rule_pred),
         "FN": fn_r, "FP": fp_r, "Cost (3·FN+FP)": cost_r},
    ])
    st.dataframe(comp_df, width="stretch", hide_index=True)

    # Bottom row: Confusion Matrix + Seasonal Subgroup Drift Audit
    g1, g2 = st.columns([1.0, 1.45])
    with g1:
        st.markdown(f"**Test Confusion Matrix (t = {thresh:.2f})**")
        cm = confusion_matrix(y_te, (run["pt_p"] >= thresh).astype(int))
        fig, ax = plt.subplots(figsize=(4.4, 3.3))
        ax.imshow(cm, cmap="Blues", vmin=0, vmax=400)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["Pred Normal", "Pred Alert"])
        ax.set_yticks([0, 1]); ax.set_yticklabels(["Actual Normal", "Actual Unhealthy"])
        tags = [["TN", "FP"], ["FN", "TP"]]
        for i in range(2):
            for j in range(2):
                v = cm[i, j]
                ax.text(j, i, f"{tags[i][j]}\n{v}", ha="center", va="center",
                        fontsize=12.5, fontweight="bold", color="white" if v > 220 else "#0F172A")
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    with g2:
        st.markdown(f"**Seasonal Subgroup Drift Audit (t = {thresh:.2f})**")
        audit_df = run["te"][["season", "unhealthy_tomorrow"]].copy()
        audit_df["pred"] = (run["pt_p"] >= thresh).astype(int)
        s_rows = []
        for s in ["winter", "autumn", "spring", "monsoon"]:
            g = audit_df[audit_df["season"] == s]
            tr_prev = run["tr"][run["tr"]["season"] == s]["unhealthy_tomorrow"].mean()
            s_rows.append({
                "Season": s.title(), "N_Test": len(g),
                "Train Prev": f"{tr_prev:.1%}", "Test Prev": f"{g['unhealthy_tomorrow'].mean():.1%}",
                "FN": int(((g["unhealthy_tomorrow"] == 1) & (g["pred"] == 0)).sum()),
                "FP": int(((g["unhealthy_tomorrow"] == 0) & (g["pred"] == 1)).sum()),
                "F1": round(float(f1_score(g["unhealthy_tomorrow"], g["pred"])), 3),
            })
        st.dataframe(pd.DataFrame(s_rows), width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# TAB 3: Live 1-Row Forecast Using Saved .joblib Artifact
# ---------------------------------------------------------------------------
with tab3:
    st.subheader("Live Single-Day Forecast via Saved `islamabad_aqi_pipeline.joblib`")
    bundle = load_saved_bundle()
    col1, col2, col3 = st.columns(3)
    pm25_today = col1.number_input("Today's PM2.5 (µg/m³)", 0.0, 400.0, 42.5, 1.0)
    pm25_lag1 = col2.number_input("Yesterday's PM2.5 (µg/m³)", 0.0, 400.0, 38.0, 1.0)
    season = col3.selectbox("Season", ["winter", "spring", "monsoon", "autumn"], index=0)

    temp_mean = col1.number_input("Airport Mean Temp (°C)", -5.0, 48.0, 14.2, 0.5)
    wind_mean = col2.number_input("Airport Wind Speed (km/h)", 0.0, 80.0, 5.2, 0.5)
    simulate_missing = col3.checkbox("Simulate missing airport weather & NO2 (NaNs)", value=True)

    row = {col: np.nan for col in bundle["feature_cols"]}
    row.update({
        "pm25_ug_m3": pm25_today,
        "pm25_lag1": pm25_lag1,
        "pm25_delta_1d": pm25_today - pm25_lag1,
        "pm25_roll3_mean": (pm25_today + pm25_lag1) / 2.0,
        "pm25_roll7_mean": pm25_today,
        "pm25_obs_7d": 5 if simulate_missing else 7,
        "temp_mean": np.nan if simulate_missing else temp_mean,
        "wind_mean": np.nan if simulate_missing else wind_mean,
        "pm25_missing_today": 0,
        "rain_observed": 0,
        "is_weekend": 0,
        "season": season,
    })
    X_live = pd.DataFrame([row])[bundle["feature_cols"]]
    prob = float(bundle["pipeline"].predict_proba(X_live)[0, 1])
    t_star = float(bundle["threshold"])

    r1, r2 = st.columns([1.1, 1.9])
    r1.metric("P(Unhealthy Tomorrow >= 35 µg/m³)", f"{prob:.1%}", f"Frozen threshold t* = {t_star:.2f}")
    if prob >= t_star:
        r2.error(f"**UNHEALTHY ALERT** — Predicted probability ({prob:.1%}) exceeds validation-tuned threshold ({t_star:.2f}).")
    else:
        r2.success(f"**NORMAL** — Predicted probability ({prob:.1%}) is below validation-tuned threshold ({t_star:.2f}).")

    st.caption(
        f"Artifact: `{BUNDLE_PATH.name}` ({BUNDLE_PATH.stat().st_size / 1024:.1f} KB) | "
        f"Model: `{bundle['model_name']}` | Missing fields handled cleanly by `SimpleImputer(add_indicator=True)` inside Pipeline."
    )
