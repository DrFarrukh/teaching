"""Stage 2: Leakage-safe scikit-learn Pipeline training, validation tuning & serialization.

Run from repo root:
    python src/train.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import (
    ALL_FEATURES,
    BUNDLE_PATH,
    CAT_FEATURES,
    DATE_COL,
    FEATURES_PATH,
    LOG_PATH,
    NUM_FEATURES,
    SEED,
    TARGET_COL,
    TEST_PREDS_PATH,
    TRAIN_FRAC,
    VAL_FRAC,
)


def chronological_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = df.sort_values(DATE_COL).reset_index(drop=True)
    n = len(df)
    i_train = int(n * TRAIN_FRAC)
    i_val = int(n * (TRAIN_FRAC + VAL_FRAC))
    train_df = df.iloc[:i_train].copy()
    val_df = df.iloc[i_train:i_val].copy()
    test_df = df.iloc[i_val:].copy()

    # Automated leakage check: strict temporal separation
    assert train_df[DATE_COL].max() < val_df[DATE_COL].min(), "Train/Val temporal overlap!"
    assert val_df[DATE_COL].max() < test_df[DATE_COL].min(), "Val/Test temporal overlap!"
    return train_df, val_df, test_df


def build_pipeline(estimator) -> Pipeline:
    num_pipe = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    cat_pipe = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("ohe", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    pre = ColumnTransformer(
        [
            ("num", num_pipe, NUM_FEATURES),
            ("cat", cat_pipe, CAT_FEATURES),
        ]
    )
    return Pipeline([("prep", pre), ("clf", estimator)])


def evaluate_probs(y_true: np.ndarray, probs: np.ndarray, threshold: float) -> dict[str, float]:
    preds = (probs >= threshold).astype(int)
    return {
        "roc_auc": float(roc_auc_score(y_true, probs)) if len(np.unique(y_true)) > 1 else 0.0,
        "pr_auc": float(average_precision_score(y_true, probs)) if len(np.unique(y_true)) > 1 else 0.0,
        "precision": float(precision_score(y_true, preds, zero_division=0)),
        "recall": float(recall_score(y_true, preds, zero_division=0)),
        "f1": float(f1_score(y_true, preds, zero_division=0)),
    }


def tune_threshold_on_val(y_val: np.ndarray, probs_val: np.ndarray) -> float:
    best_t, best_f1 = 0.50, -1.0
    for t in np.linspace(0.15, 0.85, 29):
        score = f1_score(y_val, (probs_val >= t).astype(int), zero_division=0)
        if score > best_f1:
            best_f1 = score
            best_t = float(round(t, 3))
    return best_t


def run_train() -> dict:
    df = pd.read_parquet(FEATURES_PATH)
    data_hash = hashlib.sha256(FEATURES_PATH.read_bytes()).hexdigest()[:12]
    train_df, val_df, test_df = chronological_split(df)

    X_train, y_train = train_df[ALL_FEATURES], train_df[TARGET_COL].to_numpy()
    X_val, y_val = val_df[ALL_FEATURES], val_df[TARGET_COL].to_numpy()
    X_test, y_test = test_df[ALL_FEATURES], test_df[TARGET_COL].to_numpy()

    candidates = {
        "baseline_dummy": DummyClassifier(strategy="most_frequent"),
        "logistic_regression": LogisticRegression(max_iter=500, random_state=SEED),
        "random_forest": RandomForestClassifier(n_estimators=150, max_depth=6, random_state=SEED),
    }

    results = {}
    fitted_models = {}
    for name, est in candidates.items():
        pipe = build_pipeline(est)
        pipe.fit(X_train, y_train)
        val_probs = pipe.predict_proba(X_val)[:, 1]
        t_star = 0.50 if name == "baseline_dummy" else tune_threshold_on_val(y_val, val_probs)
        val_metrics = evaluate_probs(y_val, val_probs, t_star)
        results[name] = {"threshold": t_star, "val": val_metrics}
        fitted_models[name] = pipe

    # Select best non-dummy candidate strictly by validation PR-AUC
    best_name = max(
        [k for k in candidates if k != "baseline_dummy"],
        key=lambda k: results[k]["val"]["pr_auc"],
    )
    best_pipe = fitted_models[best_name]
    best_t = results[best_name]["threshold"]

    # Freeze and evaluate once on held-out test set
    for name, pipe in fitted_models.items():
        test_probs = pipe.predict_proba(X_test)[:, 1]
        results[name]["test"] = evaluate_probs(y_test, test_probs, results[name]["threshold"])

    test_out = test_df[[DATE_COL, "region", TARGET_COL]].copy()
    test_out["pred_prob"] = best_pipe.predict_proba(X_test)[:, 1]
    test_out.to_parquet(TEST_PREDS_PATH, index=False)

    bundle = {
        "model_name": best_name,
        "pipeline": best_pipe,
        "threshold": best_t,
        "num_features": NUM_FEATURES,
        "cat_features": CAT_FEATURES,
        "all_features": ALL_FEATURES,
        "data_hash": data_hash,
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    joblib.dump(bundle, BUNDLE_PATH)

    log_payload = {
        "generated_at_utc": bundle["trained_at_utc"],
        "data_hash": data_hash,
        "seed": SEED,
        "selected_model": best_name,
        "selected_threshold": best_t,
        "splits": {
            "train": [train_df[DATE_COL].min().strftime("%Y-%m-%d"), train_df[DATE_COL].max().strftime("%Y-%m-%d"), len(train_df)],
            "val": [val_df[DATE_COL].min().strftime("%Y-%m-%d"), val_df[DATE_COL].max().strftime("%Y-%m-%d"), len(val_df)],
            "test": [test_df[DATE_COL].min().strftime("%Y-%m-%d"), test_df[DATE_COL].max().strftime("%Y-%m-%d"), len(test_df)],
        },
        "metrics": results,
    }
    LOG_PATH.write_text(json.dumps(log_payload, indent=2), encoding="utf-8")
    print(f"Selected {best_name} (t*={best_t}) -> {BUNDLE_PATH}")
    return log_payload


if __name__ == "__main__":
    run_train()
