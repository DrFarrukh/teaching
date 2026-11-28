# CS-808 Tools and Techniques for Data Science — Semester Project Specification

**Fall 2026 · End-to-End Reproducible Pipeline & Interactive Dashboard**

| Item | Details |
|---|---|
| **Deliverable** | **Locally reproducible GitHub repository** containing an end-to-end data & ML pipeline, automated `pytest` verification suite, **interactive Streamlit Dashboard**, and **1-Page System / Model Card** (**no conference paper**) |
| **Team Size** | **2–3 students** per team (explicit member contribution section in `README.md`) |
| **Final Submission Due** | **Friday, 11 December 2026, 23:59 PKT** (GitHub repo link + frozen ZIP snapshot) |
| **Audit, Demo & Viva** | **Week 15 class session** (Peer Artifact Reproduction Audit + 5-min live demo + individual viva) |
| **Deployment Requirement** | **Locally reproducible** (`streamlit run app.py` on a clean environment); cloud deployment is optional and not required |
| **Starter Kit** | `CS808_Project_Starter.zip` (clean repo scaffold: `src/`, `tests/`, 4-tab `app.py`, `SYSTEM_CARD.md`, `requirements.txt`) |

---

## 1. Objective & Engineering Philosophy

Unlike a research-paper course, **CS-808 is a data science engineering course**. There is **no conference paper** for this project. Instead, your team will build a **working, tested, locally reproducible data product** that connects every stage of the pipeline covered in Lectures 1–10:

```text
Raw Multi-Table / Time-Indexed / Text Data
   │
   ▼  (1) Data Contract + Reproducible Prep (pandas and/or DuckDB SQL → Parquet)
   │
   ▼  (2) Leakage-Safe Modeling (scikit-learn ColumnTransformer + Pipeline + joblib)
   │
   ▼  (3) Automated Verification (pytest schema, join, leakage & pipeline tests + run log)
   │
   ▼  (4) Interactive Streamlit Dashboard (4-Tab Decision & Live Scoring Product)
   │
   ▼  (5) 1-Page System / Model Card + Clean-Room Peer Reproduction Audit
```

**The Golden Test:** On Week 15, another team will clone/unzip your repository on their machine, install `requirements.txt`, run your pipeline, run `pytest`, and launch `streamlit run app.py` **without asking you for help or editing hardcoded paths**.

---

## 2. Core Pipeline & Dashboard Requirements

### 2.1 Raw Data & Explicit Data Contract (`data/` + `DATA_CONTRACT.md`)
- Use a real-world dataset with genuine engineering structure — at least one of:
  - Multi-table relational data requiring validated joins (e.g., entity + events/weather/metadata), **or**
  - Time-indexed / sensor / operational logs requiring gap-aware lags and rolling windows, **or**
  - Mixed tabular + free-text fields (combining numeric/categorical columns with train-only `TfidfVectorizer` from Lecture 9).
- Document a concise **Data Contract**: grain (what one row represents), primary/foreign keys, expected dtypes, valid ranges, missing-value codes (never silent zero-filling!), and license/provenance.
- Include the raw data (or a deterministic download/subset script if the raw files exceed 50 MB) so the project runs completely **locally and offline** once cloned.

### 2.2 Reproducible Data Preparation (`src/prepare.py`)
- Implement clean, deterministic preparation using **`pandas` and/or DuckDB SQL** (CTEs, validated joins, explicit `NaN` preservation, gap-aware lag/window features).
- Save the analysis-ready feature table in **Parquet** format (`outputs/features.parquet`) and log basic row-reconciliation counts (raw rows → post-join → post-cleaning) so no rows vanish silently.
- Zero Jupyter execution-order traps: running `python src/prepare.py` from the repository root must regenerate the prepared dataset cleanly from scratch.

### 2.3 Leakage-Safe ML Pipeline & Experiment Log (`src/train.py`)
- Use a **valid holdout split**: chronological split for time-ordered data or grouped split (`GroupKFold` / `GroupShuffleSplit`) for repeated entities/subjects — never random split across leaking time steps or subjects.
- Wrap **all** preprocessing (imputation, scaling, one-hot encoding, and `TfidfVectorizer` if text is included) and the estimator inside a single **`scikit-learn` `ColumnTransformer` + `Pipeline`** fitted strictly on training data.
- Compare at least **one simple/naive baseline** (e.g., persistence rule, majority class, or linear/logistic baseline) against at least **one stronger model** under identical preprocessing and validation splits.
- If tuning a decision threshold or hyperparameters, tune **only on the validation set** and evaluate the frozen model once on the held-out test set.
- Save:
  1. Complete serialized pipeline bundle (`outputs/model_bundle.joblib`, storing the fitted `Pipeline`, frozen threshold, feature schema, and metadata).
  2. Structured experiment run log (`outputs/experiment_log.json` or `.csv`) recording timestamp, model name, parameters, split dates/groups, validation & test metrics, and input data hash.

### 2.4 Automated Verification Suite (`tests/test_pipeline.py`)
Write a runnable **`pytest`** suite (minimum **5 meaningful tests**) covering:
1. **Schema & Contract Checks:** required columns exist, dtypes match, primary keys are unique, numeric values stay within valid physical/domain bounds, no sentinel zeros left unflagged.
2. **Split & Leakage Checks:** zero overlap of time/groups between `train`, `val`, and `test` (e.g., `max(train_date) < min(val_date) < min(test_date)` or disjoint group IDs).
3. **Pipeline End-to-End Smoke Test:** loading `outputs/model_bundle.joblib`, scoring a valid sample (including a sample with missing numeric/unseen categorical values to verify graceful imputation/handling), and confirming valid output shape and probability range `[0, 1]`.

### 2.5 Interactive Streamlit Dashboard (`app.py`) — 4-Tab Blueprint
Build a clean, responsive local Streamlit app (`streamlit run app.py`, following Lecture 8's `app_dual_pipeline_streamlit.py` pattern) organized into **four purposeful tabs**:

1. **Tab 1 — Data Health & Provenance Audit**
   - Source summary, dataset grain, row-reconciliation counts, missingness breakdown by column/period, and live Data Contract pass/fail indicators.
2. **Tab 2 — Interactive EDA & Subgroup Slicing**
   - Working filters (time window, category, region/group, etc.), clear summary KPIs with explicit denominators, and 2–4 clean diagnostic charts (no cluttered dashboards or misleading truncated axes).
3. **Tab 3 — Model & Decision Lab**
   - Side-by-side baseline vs. pipeline metrics on validation and held-out test splits, confusion matrix / residual plot, **interactive threshold slider** (or decision-parameter control) showing real-time precision/recall/cost tradeoff, and a **subgroup error audit** table/chart.
4. **Tab 4 — Live Scoring / What-If Tool**
   - Loads `outputs/model_bundle.joblib` directly (never retrains inside the UI click handler!).
   - Accepts user inputs (form controls or CSV upload), **validates out-of-range or missing inputs gracefully** with clear warnings, displays the live prediction/score + decision label, and shows the key scope caveats from your System Card.

### 2.6 Documentation: `README.md` + 1-Page System / Model Card (`SYSTEM_CARD.md`)
Instead of a research paper, maintain two crisp engineering documents:
- **`README.md`:** Project overview, repository tree, exact 3-command local setup (`pip install -r requirements.txt` → `python src/prepare.py && python src/train.py && pytest` → `streamlit run app.py`), and **Team Member Contributions** table.
- **`SYSTEM_CARD.md` (≈1 page):** Intended use & target users, data coverage & known biases, validation protocol & subgroup failure modes, drift/monitoring triggers (how you would detect breakage in production), ethical risks, and **one explicit out-of-scope / refused use case**.

---

## 3. Recommended Repository Layout

```text
teamXX-cs808-project/
├── README.md                 # Setup, 3-command quickstart, team contributions
├── SYSTEM_CARD.md            # 1-page Model / System Card
├── DATA_CONTRACT.md          # Grain, keys, types, ranges, missingness policy
├── requirements.txt          # Pinned or clean dependency list
├── data/
│   └── raw/                  # Immutable raw files (or fetch script if >50 MB)
├── src/
│   ├── __init__.py
│   ├── config.py             # Paths, seeds, feature lists, constants
│   ├── prepare.py            # pandas / DuckDB SQL cleaning → outputs/features.parquet
│   └── train.py              # Leakage-safe sklearn Pipeline → outputs/model_bundle.joblib + log
├── tests/
│   └── test_pipeline.py      # pytest schema, leakage, and pipeline smoke tests
├── outputs/
│   ├── features.parquet      # Generated prepared dataset
│   ├── model_bundle.joblib   # Serialized fitted Pipeline + metadata
│   └── experiment_log.json   # Reproducible run metrics & metadata
└── app.py                    # 4-tab interactive Streamlit dashboard
```

---

## 4. Schedule & Week 15 Evaluation Format

| Milestone | Date | Deliverable |
|---|---|---|
| **Final Repository Submission** | **Friday, 11 December 2026, 23:59 PKT** | GitHub repo link + frozen ZIP snapshot (`CS808_Project_TeamXX.zip`) with all code, tests, `SYSTEM_CARD.md`, and local reproduction instructions. |
| **Week 15: Peer Reproduction Audit** | **Week 15 Class (30 min)** | Another team clones/unzips your repo, executes your `README.md` commands + `pytest` + `streamlit run app.py`, and records pass/fail results on the audit sheet. |
| **Week 15: Live Demo & Viva** | **Week 15 Class (5 min demo + 2–3 min viva)** | Live walkthrough of `prepare → train → pytest → 4-tab Streamlit app`, followed by individual technical questioning on your SQL/pandas transforms, leakage defenses, tests, and failure modes. |

---

## 5. Grading Rubric (100%)

| Component | Weight | What Earns Full Credit |
|---|---:|---|
| **End-to-End Pipeline & Leakage-Free Engineering** | **30%** | Clean `pandas`/DuckDB SQL prep, Parquet output, validated keys/missingness, `ColumnTransformer` + `Pipeline`, honest baseline, valid chronological/grouped split, `joblib` serialization + experiment log. |
| **Automated Testing (`pytest`) & Local Reproducibility** | **20%** | ≥5 meaningful tests (schema, leakage, smoke) passing cleanly; repo runs end-to-end from a fresh environment using relative paths without manual fixes. |
| **Interactive Streamlit Dashboard Craft** | **25%** | All 4 tabs functional, fast, and clear; live `.joblib` inference with graceful input validation; interactive threshold/decision lab; honest visual encodings & denominators. |
| **System / Model Card & Data Contract** | **10%** | Clear grain/keys/missingness contract, honest subgroup failure analysis, realistic drift/monitoring plan, and explicit out-of-scope refusal. |
| **Peer Audit, Live Demo & Individual Viva** | **15%** | Clean peer reproduction pass, crisp 5-minute live demo, and every team member able to independently defend pipeline code, tests, and limitations. |

> **Authorship Rule:** Individual grades may be adjusted based on the **Team Contributions Table** and **Individual Viva**. Inability to explain code, SQL queries, tests, or dashboard logic credited to you counts as lack of authorship.

---

## 6. Course Policies

### AI Assistance Policy
You may use AI tools for debugging, Streamlit layout help, or refactoring, provided you document AI usage in `README.md` and understand every line submitted. Hardcoded fake metrics, bypassed `pytest` tests (e.g., `assert True`), or unexplainable code in the live viva will result in heavy penalties or zero credit.

### Dual-Enrolled Students (CS-808 + AI-854)
If a student is enrolled in both CS-808 (Tools & Tech) and AI-854 (DAV):
- Choosing **separate datasets** is strongly recommended.
- Reusing a raw dataset across both courses is permitted **only with prior written instructor approval** and requires **strictly distinct deliverables and separate repositories** (CS-808 builds the engineered SQL/pandas/sklearn pipeline, `pytest` suite, and interactive Streamlit product; AI-854 writes a 6-page IEEE data-forensics and analytical research paper).
