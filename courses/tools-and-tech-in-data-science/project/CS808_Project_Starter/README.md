# CS-808 Semester Project — End-to-End Pipeline & Dashboard Starter

> **Replace this demo scaffold with your team's real dataset, SQL/pandas transformations, leakage-safe `scikit-learn` pipeline, automated tests, and 4-tab Streamlit dashboard.**

## Quickstart (3-Command Local Reproduction)

```bash
pip install -r requirements.txt
python src/prepare.py && python src/train.py && pytest
streamlit run app.py
```

Every path in this repository is relative to the repository root so another team can clone/unzip it and run all commands locally without edits.

## Repository Structure

```text
├── README.md                 # Setup, quickstart, team contributions, AI disclosure
├── DATA_CONTRACT.md          # Grain, keys, dtypes, ranges, missingness policy
├── SYSTEM_CARD.md            # 1-page Model / System Card (limits, drift, ethics)
├── requirements.txt          # Python dependencies
├── data/raw/                 # Immutable raw data files (replace sample_daily.csv)
├── src/
│   ├── config.py             # Shared paths, seeds, schema & split constants
│   ├── prepare.py            # Reproducible pandas/DuckDB prep → outputs/features.parquet
│   └── train.py              # Leakage-safe sklearn Pipeline → outputs/model_bundle.joblib + log
├── tests/
│   └── test_pipeline.py      # pytest schema, leakage, and pipeline smoke checks
├── outputs/                  # Generated artifacts (features.parquet, model_bundle.joblib, logs)
└── app.py                    # 4-tab interactive Streamlit dashboard
```

## Team Member Contributions (Update Before Submission)

| Member Name | Roll / ID | Primary Ownership (Data/SQL, Pipeline/Tests, Dashboard, System Card) |
|---|---|---|
| Member 1 | `ID-001` | *(Specify exact modules owned)* |
| Member 2 | `ID-002` | *(Specify exact modules owned)* |
| Member 3 | `ID-003` | *(Specify exact modules owned)* |

## AI Assistance Disclosure (Update Before Submission)
State any AI tools used for debugging or UI boilerplate and confirm every team member can independently explain every script, query, test, and chart in the Week 15 viva.

## Key Deadlines (Fall 2026)
- **Final Repository + Frozen ZIP Due:** Friday, 11 December 2026, 23:59 PKT
- **Peer Reproduction Audit + 5-Min Live Demo & Viva:** Week 15 class session
