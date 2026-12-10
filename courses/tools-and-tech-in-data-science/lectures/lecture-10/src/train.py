"""Leakage-safe training, validation threshold selection, joblib bundling & experiment logging.

Run from Lecture 10 root:
    python -m src.train
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import (
    ALL_FEATURES,
    BUNDLE_PATH,
    CATEGORICAL_FEATURES,
    COST_FN,
    COST_FP,
    DATE_COL,
    EXPERIMENTS_CSV,
    EXPERIMENTS_JSONL,
    FEATURES_PATH,
    NUMERIC_FEATURES,
    OUTPUTS_DIR,
    RANDOM_SEED,
    TARGET_COL,
    TEST_MIN_YEAR,
    TRAIN_END_YEAR,
    VAL_YEAR,
)


def chronological_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    years = pd.to_datetime(df[DATE_COL]).dt.year
    train_df = df[years <= TRAIN_END_YEAR].copy()
    val_df = df[years == VAL_YEAR].copy()
    test_df = df[years >= TEST_MIN_YEAR].copy()
    return train_df, val_df, test_df


def build_preprocessor(scale_numeric: bool = True) -> ColumnTransformer:
    num_steps: list[tuple[str, Any]] = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        num_steps.append(("scaler", StandardScaler()))
    cat_pipe = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        [
            ("num", Pipeline(num_steps), NUMERIC_FEATURES),
            ("cat", cat_pipe, CATEGORICAL_FEATURES),
        ]
    )


def expected_cost(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    fn = int(((y_true == 1) & (y_pred == 0)).sum())
    fp = int(((y_true == 0) & (y_pred == 1)).sum())
    return float((fn * COST_FN + fp * COST_FP) / len(y_true))


def choose_val_threshold(y_val: np.ndarray, p_val: np.ndarray) -> tuple[float, float]:
    best_t, best_cost = 0.50, float("inf")
    for t in np.linspace(0.05, 0.90, 86):
        c = expected_cost(y_val, (p_val >= t).astype(int))
        if c < best_cost:
            best_cost = c
            best_t = float(t)
    return round(best_t, 3), round(best_cost, 2)


def get_git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], stderr=subprocess.DEVNULL, text=True
        ).strip()
    except Exception:
        return "local-uncommitted"


def measure_latency_ms(pipe: Pipeline, X_sample: pd.DataFrame, n_runs: int = 40) -> float:
    one = X_sample.iloc[[0]]
    _ = pipe.predict_proba(one)  # warmup
    t0 = time.perf_counter()
    for _ in range(n_runs):
        _ = pipe.predict_proba(one)
    return round((time.perf_counter() - t0) * 1000.0 / n_runs, 3)


def evaluate_models() -> dict[str, Any]:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(FEATURES_PATH)
    data_sha = hashlib.sha256(FEATURES_PATH.read_bytes()).hexdigest()[:12]
    train_df, val_df, test_df = chronological_split(df)

    X_train, y_train = train_df[ALL_FEATURES], train_df[TARGET_COL].to_numpy()
    X_val, y_val = val_df[ALL_FEATURES], val_df[TARGET_COL].to_numpy()
    X_test, y_test = test_df[ALL_FEATURES], test_df[TARGET_COL].to_numpy()

    candidates = [
        ("baseline_majority", DummyClassifier(strategy="prior"), False, {"strategy": "prior"}),
        (
            "logreg_l2",
            LogisticRegression(C=1.0, max_iter=500, random_state=RANDOM_SEED),
            True,
            {"C": 1.0, "penalty": "l2"},
        ),
        (
            "rf_depth8",
            RandomForestClassifier(n_estimators=150, max_depth=8, min_samples_leaf=5, random_state=RANDOM_SEED),
            False,
            {"n_estimators": 150, "max_depth": 8},
        ),
        (
            "hgb_tuned",
            HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=120, random_state=RANDOM_SEED),
            False,
            {"max_depth": 4, "learning_rate": 0.05, "max_iter": 120},
        ),
    ]

    git_sha = get_git_commit()
    run_records: list[dict[str, Any]] = []
    fitted_bundles: dict[str, dict[str, Any]] = {}

    for model_name, clf, scale_num, params in candidates:
        pipe = Pipeline([("prep", build_preprocessor(scale_numeric=scale_num)), ("clf", clf)])
        t_fit0 = time.perf_counter()
        pipe.fit(X_train, y_train)
        fit_ms = round((time.perf_counter() - t_fit0) * 1000.0, 1)

        p_val = pipe.predict_proba(X_val)[:, 1]
        p_test = pipe.predict_proba(X_test)[:, 1]

        # Threshold tuned strictly on validation set!
        if model_name == "baseline_majority":
            # Theoretical Bayes threshold t* = C_FP / (C_FP + C_FN) = 100 / 600 = 0.167
            thr = round(COST_FP / (COST_FP + COST_FN), 3)
            val_cost = round(expected_cost(y_val, (p_val >= thr).astype(int)), 2)
        else:
            thr, val_cost = choose_val_threshold(y_val, p_val)

        pred_test_05 = (p_test >= 0.50).astype(int)
        pred_test_thr = (p_test >= thr).astype(int)

        lat_ms = measure_latency_ms(pipe, X_test)
        tmp_path = OUTPUTS_DIR / f"_tmp_{model_name}.joblib"
        joblib.dump(pipe, tmp_path, compress=3)
        size_kb = round(tmp_path.stat().st_size / 1024.0, 1)
        tmp_path.unlink()

        rec = {
            "timestamp_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "run_id": f"{model_name}_{data_sha}",
            "model_name": model_name,
            "params_json": json.dumps(params, sort_keys=True),
            "data_sha256": data_sha,
            "git_commit": git_sha,
            "n_train": int(len(train_df)),
            "n_val": int(len(val_df)),
            "n_test": int(len(test_df)),
            "val_pr_auc": round(float(average_precision_score(y_val, p_val)), 4),
            "val_roc_auc": round(float(roc_auc_score(y_val, p_val)), 4),
            "threshold": float(thr),
            "val_cost": float(val_cost),
            "test_pr_auc": round(float(average_precision_score(y_test, p_test)), 4),
            "test_roc_auc": round(float(roc_auc_score(y_test, p_test)), 4),
            "test_f1_at_05": round(float(f1_score(y_test, pred_test_05, zero_division=0)), 4),
            "test_f1_at_thr": round(float(f1_score(y_test, pred_test_thr, zero_division=0)), 4),
            "test_precision_at_thr": round(float(precision_score(y_test, pred_test_thr, zero_division=0)), 4),
            "test_recall_at_thr": round(float(recall_score(y_test, pred_test_thr, zero_division=0)), 4),
            "test_cost_at_05": round(expected_cost(y_test, pred_test_05), 2),
            "test_cost_at_thr": round(expected_cost(y_test, pred_test_thr), 2),
            "fit_ms": fit_ms,
            "latency_ms": lat_ms,
            "model_size_kb": size_kb,
        }
        run_records.append(rec)
        fitted_bundles[model_name] = {
            "pipeline": pipe,
            "model_name": model_name,
            "threshold": float(thr),
            "features": ALL_FEATURES,
            "numeric_features": NUMERIC_FEATURES,
            "categorical_features": CATEGORICAL_FEATURES,
            "data_sha256": data_sha,
            "git_commit": git_sha,
            "metrics": rec,
        }

    # Select winner strictly by lowest validation expected cost (tie-break: highest val_pr_auc)
    non_baseline = [r for r in run_records if r["model_name"] != "baseline_majority"]
    winner = min(non_baseline, key=lambda r: (r["val_cost"], -r["val_pr_auc"]))
    winner_bundle = fitted_bundles[winner["model_name"]]
    joblib.dump(winner_bundle, BUNDLE_PATH, compress=3)

    # Write structured experiment logs (JSONL + CSV)
    with EXPERIMENTS_JSONL.open("w") as f:
        for r in run_records:
            f.write(json.dumps(r) + "\n")
    pd.DataFrame(run_records).to_csv(EXPERIMENTS_CSV, index=False)

    print(f"Logged {len(run_records)} runs -> {EXPERIMENTS_JSONL.name} & {EXPERIMENTS_CSV.name}")
    print(f"Selected winner by val_cost: {winner['model_name']} (thr={winner['threshold']}, val_cost={winner['val_cost']}, test_cost={winner['test_cost_at_thr']}, test_pr_auc={winner['test_pr_auc']}, size={BUNDLE_PATH.stat().st_size/1024:.1f} KB)")
    return {"winner": winner, "runs": run_records}


if __name__ == "__main__":
    evaluate_models()
