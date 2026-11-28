# AI-854 Data Analysis and Visualization — Semester Project Specification

**Fall 2026 · Graduate Data-Centric Research Project**

| Item | Details |
|---|---|
| **Deliverable** | **6-page IEEE 2-column conference paper** (strictly 6 pages *including* references) + reproducible code repository + Point-by-Point Rebuttal |
| **Team Size** | **2–3 students** per team (explicit member contribution table required) |
| **Template** | IEEE Conference 2-column (`IEEEtran` LaTeX/Overleaf strongly recommended; official IEEE Word template accepted) |
| **Round-1 Draft Due** | **Sunday, 6 December 2026, 23:59 PKT** (complete 6-page paper PDF + code repository) |
| **Instructor Reviews Returned** | **Tuesday, 8 December 2026** (numbered review comments: `M1..Mn`, `m1..mn`) |
| **Final Resubmission Due** | **Friday, 11 December 2026, 23:59 PKT** (revised 6-page PDF with changes highlighted + Rebuttal Table + final code) |
| **Defense / Viva** | **Week 15 class session** (5–6 min evidence pitch + individual technical viva) |
| **Starter Kit** | `AI854_Project_Starter.zip` (tested `IEEEtran` LaTeX template, `rebuttal_template.md`, `pre_submission_checklist.md`) |

---

## 1. Objective & Course Identity

Because MS-AI students already bring strong backgrounds across AI, Machine Learning, Deep Learning, and Deep Generative Models (DGM), this project is **not** a generic "run five models and report accuracy" benchmark.

In **AI-854**, the **data and the evidence chain are the stars of the paper**, and ML/DL/DGM models serve as **analytical instruments** evaluated with statistical, visual, and decision-making rigor:

> **Central Question:** *Can your team audit a real dataset, build a defensible visual and statistical argument, pair it with an ML/DL/DGM model, and evaluate what decisions the evidence actually supports — and what claims it must refuse?*

This project follows a real peer-reviewed conference cycle:
1. Your team submits a **complete Round-1 6-page IEEE manuscript** and reproducible repository.
2. The instructor reviews every submission and returns numbered Major (`M`) and Minor (`m`) comments.
3. Your team **addresses every comment**, updates figures/analyses/text as needed, and resubmits with a **Point-by-Point Response Letter (Rebuttal Table)**.
4. Final grades are awarded after Round-2 resubmission and individual viva.

> **Voluntary Post-Grading Conference Track:** After final course grades are locked, teams whose revised manuscripts reach publication quality may be invited to collaborate with the instructor to extend and submit the work to a peer-reviewed conference venue. Participation is **strictly voluntary** and has **zero effect on course grades**.

---

## 2. Core Technical Requirements

Your paper and repository **must** integrate all five pillars below:

### 2.1 Data Collection Forensics & Provenance Audit
Directly integrate your **Lecture 8 Dataset Collection Sheet** into the paper's Data section:
- Exact data source, license, collection modality (primary vs. secondary), and unit of observation.
- **Target population vs. actual sampling frame** (who/what is covered, under-represented, or missing; exact denominators).
- **Forensic quality audit:** missingness patterns (MCAR / MAR / MNAR), sentinel values (`0`, `-999`), clipping/saturation, rounding bias, duplicate keys, or site/demographic skew — supported by **at least one diagnostic audit figure or table**.
- Transparent record of cleaning/exclusion rules (showing row counts before and after every filter so no subgroup is silently erased).

### 2.2 Diagnostic EDA & Publication-Grade Visual Argument
- Include **3 to 5 high-craft principal figures** (multi-panel figures allowed) where every figure directly advances a specific analytical claim.
- Follow AI-854 visual integrity principles: honest axes and baselines (no truncated bar axes or area distortion), explicit denominators and units, uncertainty/distributions shown (not bare averages), and confounding / subgroup checks (watch for Simpson's paradox or regime shifts).
- Every figure must have a **self-contained caption** stating the takeaway, sample size `N`, and key caveat.

### 2.3 ML / DL / DGM Modeling as an Analytical Instrument
- You are **free to choose any model family, optimizer, and software stack** appropriate to your question and data modality: classical ML (regression, tree ensembles, clustering/PCA), Deep Learning (MLP, CNN, RNN, Transformer, GNN), or Deep Generative Models (e.g., VAE/GAN/diffusion-based augmentation, anomaly detection, or representation learning), using any standard reproducible libraries (e.g., Python/R, scikit-learn, XGBoost/LightGBM, PyTorch, TensorFlow/Keras, Matplotlib/Seaborn/Plotly).
- **Mandatory rigor rules:**
  - Justify why your chosen model and visualization/analysis workflow fit the question.
  - Compare against an **honest simple baseline** (e.g., naive rule, linear/logistic model, or unaugmented model) on the **exact same leakage-free split** (grouped by subject/site or chronological where time-ordered).
  - Fit all scalers, imputers, encoders, and generative augmenters **on training data only**.
  - Verify your modeling assumptions (e.g., residual diagnostics for regression, stability across seeds/scaling for clustering, or downstream utility & leakage checks if using DGM synthetic data).

### 2.4 Decision-Aware Evaluation & Subgroup Error Analysis
- Never rely on headline accuracy alone. Match metrics to prevalence and decision costs:
  - Classification: confusion matrix, precision/recall/F1, **PR vs. ROC curves** under imbalance, **explicit threshold selection under unequal false-positive vs. false-negative costs**, and calibration check where probabilities are interpreted.
  - Regression / forecasting: residual diagnostics, error distributions in original units, subgroup error breakdown.
  - Unsupervised / DGM: cluster/latent profiles in original domain units, stability checks, and downstream impact.
- Perform a **subgroup or error-slice audit** showing where the model performs unevenly (by site, demographic, season, minority class, or edge regime).

### 2.5 Limitations, Ethics & Explicit "Refused Claim"
- Dedicate a clear subsection to:
  - Coverage, measurement, and confounding limits (association ≠ causation).
  - Ethical / privacy / deployment risks.
  - **One explicit Refused Claim:** complete the statement *"Even with our cleaned dataset and best model, this evidence does **not** support claiming that..."* and state what new data or experiment would be required to test it.

---

## 3. Paper Structure & Formatting Rules

- **Format:** IEEE 2-column conference template (`\documentclass[conference]{IEEEtran}`).
- **Page Limit:** **Strictly 6 pages maximum, including all figures, tables, and references.** Papers exceeding 6 pages or altering template margins/font sizes will be penalized.
- **Visual Craft:** Export figures at ≥300 DPI (or vector PDF), readable labels at 100% zoom, colorblind-safe palettes.
- **Recommended Section Structure:**
  1. **Abstract** (150–200 words: question, data audit finding, modeling/decision result, core limitation)
  2. **I. Introduction** (real-world question, why naive analysis fails, numbered contributions)
  3. **II. Related Work** (concise positioning — 8–15 verified citations; zero fabricated references)
  4. **III. Data Provenance & Collection Forensics** (population vs. sampling frame, missingness/bias audit, cleaning log, leakage-free split)
  5. **IV. Exploratory Visual Analysis & Methodology** (key EDA findings + chosen ML/DL/DGM model, baseline, and decision-cost framework)
  6. **V. Results, Decision Analysis & Subgroup Audit** (baseline vs. model comparison, threshold/cost tradeoff, publication-grade figures, subgroup errors)
  7. **VI. Limitations, Ethics & Refused Claim** (coverage gaps, alternative explanations, explicit refused claim)
  8. **VII. Conclusion** (+ brief **Author Contributions** & **AI Assistance Disclosure** note before References)
  9. **References** (IEEE style, real verified DOIs/venues)

---

## 4. Submission, Review & Rebuttal Workflow

| Stage | Deadline | Required Deliverables |
|---|---|---|
| **Round 1: Full Draft** | **Sun 6 Dec 2026, 23:59 PKT** | `AI854_Project_TeamXX_Draft.pdf` (6-page IEEE PDF) + link/ZIP of reproducible code repository. Must be a **complete** paper (no placeholder figures or TODOs). |
| **Instructor Review** | **Tue 8 Dec 2026** | Instructor returns a structured review form with numbered Major (`M1, M2, ...`) and Minor (`m1, m2, ...`) comments. |
| **Round 2: Final Package** | **Fri 11 Dec 2026, 23:59 PKT** | 1. `AI854_Project_TeamXX_Final.pdf` (clean 6-page IEEE PDF)<br>2. `AI854_Project_TeamXX_Highlighted.pdf` (same paper with revisions highlighted in **blue** or `latexdiff`)<br>3. `AI854_Project_TeamXX_Rebuttal.pdf` (Point-by-Point Response Table addressing **every** `M` and `m` comment)<br>4. Final updated code repository link / ZIP |
| **Defense & Viva** | **Week 15 Class** | 5–6 minute evidence pitch (max 6 slides: Claim → Data Audit → Key Visuals → Model/Decision → Refused Claim) + individual questioning. |

### Rebuttal Table Format (Required in Round 2)
Every reviewer comment must appear as its own row:

| Comment ID | Reviewer Concern (Quoted / Summarized) | Exact Action Taken | Location in Revised Paper |
|---|---|---|---|
| `M1` | Missingness audit omitted site-level dropout | Added Fig. 1 heatmap showing 100% Site-C cholesterol missingness and replaced `dropna()` with indicator + train-only imputation | Section III-B, Fig. 1 (p. 2) |
| `m1` | Bar chart y-axis started at 0.70 | Reset y-axis to 0 and added 95% bootstrap CIs | Fig. 3 (p. 4) |

---

## 5. Grading Rubric (100%)

| Component | Weight | What Earns Full Credit |
|---|---:|---|
| **Round-1 Draft Completeness & Quality** | **25%** | Submitted on time; strictly ≤6 IEEE pages; full data audit, figures, baseline, and ML/DL/DGM results already completed. |
| **Final Revised Paper & Rebuttal Quality** | **50%** | Data forensics rigor, publication-grade visual storytelling, sound ML/DL/DGM + decision/cost evaluation, honest refused claim, and **complete, faithful resolution of every `M`/`m` reviewer comment** mapped in the Rebuttal Table and highlighted PDF. |
| **Reproducible Code Repository** | **15%** | Clean notebook/scripts with relative paths, fixed seeds, documented data provenance, and reproducible generation of every figure and table. |
| **Evidence Pitch & Individual Viva** | **10%** | Concise defense of claim, evidence, uncertainty, and refused claim; every member independently explains methods, charts, and code. |

> **Authorship Rule:** Individual grades may be adjusted based on the **Author Contribution Table** and **Individual Viva**. Inability to explain figures, statistical claims, or code credited to you counts as lack of authorship.

---

## 6. Course Policies

### AI Assistance Policy
You may use AI tools for code debugging, chart styling, LaTeX formatting, and prose review, provided you include a brief **AI Assistance Disclosure** before the References. **Strictly prohibited:** fabricated data, fabricated statistics, fabricated citations/DOIs, or claims you cannot defend orally. Any fabricated reference or result incurs an automatic zero on the paper component.

### Dual-Enrolled Students (AI-854 + SE-801 or CS-808)
If a student is enrolled in AI-854 alongside SE-801 (ANN) or CS-808 (Tools & Tech):
- Choosing **separate datasets and topics** is strongly recommended.
- Reusing a raw dataset/domain across two courses is permitted **only with prior written instructor approval** and requires **strictly separate questions, separate codebases, zero recycled text, and zero recycled figures** (AI-854 focuses on data forensics, visual argument, and decision-aware modeling; SE-801 focuses on neural architecture/ablations/efficiency; CS-808 focuses on production data engineering and an interactive dashboard).
