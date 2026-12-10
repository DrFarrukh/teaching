# Lecture 9: Post-Model Decision Theory, Calibration & Evaluation Forensics

**Course:** AI-854 Data Analysis and Visualization (MS AI — EE & CS Cohort)  
**Duration:** 120 minutes (6:30 – 8:30 PM, optional 5–8 min break)  
**Core Question:** *Your model is trained and AUROC looks strong — why can it still lose money, misguide clinicians, collapse on a subgroup, or fail on Day 1 in deployment?*

---

## Structure Overview (Three Sections)

| Section | Time | Focus |
|---|---|---|
| **Section 1** | 6:30–7:22 (52 min) | Why high-scoring ML/DL models fail deployment; the 5-stage Post-Model Evaluation Forensics pipeline; Bayes optimal thresholding under asymmetric costs ($t^* = C_{FP}/(C_{FP}+C_{FN})$); Decision Curve Analysis (Net Benefit vs. Treat All / Treat None); base-rate precision collapse; ranking vs. calibration (AUROC vs. Brier, NLL, ECE); post-hoc recalibration toolkit (Temperature, Platt, Isotonic, Bayes Prior-Odds Shift). |
| *Break* | 7:22–7:30 (8 min) | Short break (adjustable 0–10 min) |
| **Section 2a** | 7:30–7:56 (26 min) | **Clinical Forensics (`4-Hospital Cohort`, $N=920$):** Continuing Lecture 8's cohort without `dropna()` wipeout; Logistic Regression vs. overconfident GBDT vs. Platt-scaled GBDT; reliability diagrams; Expected Cost ($C_{FP}=\$1\text{k}, C_{FN}=\$5\text{k}$) & Decision Curve Analysis showing default $t=0.50$ loses to *Treat All*; shortcut learning (`Chol_missing` proxy hiding Switzerland's `0.505` AUROC despite `90.2%` accuracy); cross-hospital shift & prior-odds recalibration. |
| **Section 2b** | 7:56–8:14 (18 min) | **Wearable Forensics (`ASL-IMU-10×5`, $N=2{,}496$):** Continuing Lecture 8's smart-glove cohort; `MLP(128, 64)` neural overconfidence (`85.9%` mean confidence at `47.7%` unseen-user accuracy) fixed by Temperature Scaling ($T=3.31$, cutting ECE by 74% with zero accuracy change); rare-gesture ($\pi = 1.9\%$) ROC vs. PR-AUC exposing Lecture 8's clipping collapse; overlapping-window split leakage (`+17.3 pp` leakage inflation) & per-subject / hardware-clipping slice audit. |
| **Section 3** | 8:14–8:30 (16 min) | **Evaluation Forensics Synthesis & Workshop:** Cross-domain comparison table; 6-item IEEE paper evaluation checklist (mapped to Project Section 2.4); 12-minute *Threshold & Forensics Hearing* workshop + Sunday 6 Dec Round-1 IEEE draft briefing. |

---

## Learning Outcomes

By the end of Lecture 9, students can:
1. Derive and apply **Bayes optimal decision thresholds** ($t^* = C_{FP}/(C_{FP}+C_{FN})$) under asymmetric costs and evaluate net clinical/operational value using **Decision Curve Analysis** against *Treat All* and *Treat None* baselines.
2. Distinguish **discrimination/ranking (AUROC)** from **probabilistic calibration (Reliability Diagram, Brier Score, NLL, ECE)** and apply leak-free post-hoc recalibration (**Temperature Scaling**, **Platt Scaling**, **Bayes Prior-Odds Shift**).
3. Diagnose why **AUROC and accuracy mislead under low prevalence** ($\pi \approx 1\text{–}2\%$) and use **Precision–Recall curves** to expose false-alarm floods.
4. Detect **shortcut learning**, **subgroup collapse**, **external prevalence shift**, and **overlapping-window split leakage** in real clinical and hardware-sensor pipelines.
5. Audit their own **6-page IEEE Semester Project** (Section 2.4) at conference-reviewer rigor before Round-1 submission.

---

## Audited Real-Data Anchors (`outputs/results.json`)

### 1. 4-Hospital Clinical Cohort ($N = 920$, 5-Fold Stratified OOF + External Shift)
- **Clean Setup:** Sentinel `Cholesterol = 0 → NaN`, missingness flags retained, median imputation fit strictly inside training folds (all 920 patients preserved).
- **Cost Scenario:** $C_{FP} = \text{USD } 1{,}000$, $C_{FN} = \text{USD } 5{,}000$ → Bayes $t^* = 0.167$. Zero-ML baselines: **Treat All = `447 USD/pt`**, **Treat None = `2,766 USD/pt`**.
- **Model Audit:**
  - **Logistic Regression:** AUROC `0.771`, Brier `0.193`, ECE `0.052` | Cost@0.50 = **`764 USD/pt` (loses to Treat All)** | Cost@$t^*$ = **`415 USD/pt` (beats Treat All; saves `349 USD/pt`)**.
  - **GBDT (Uncalibrated):** AUROC `0.694`, Brier `0.239`, ECE `0.137` | Cost@0.50 = `961 USD/pt` | Cost@$t^*$ = **`538 USD/pt` (still loses to Treat All!)**.
  - **GBDT + Platt Scaling:** AUROC `0.733`, Brier `0.218`, ECE `0.098` | Cost@0.50 = `655 USD/pt` | Cost@$t^*$ = **`447 USD/pt` (saves `91 USD/pt` over raw GBDT)**.
- **Shortcut & Subgroup Forensics:** Pooled LogReg AUROC = **`0.771`** (vitals-only pooled = `0.739`, weighted mean within-site = `0.661`), while **Switzerland within-site AUROC = `0.505`** (coin flip!) despite **`90.2%` Accuracy@0.50** — driven by `Chol_missing = 1` acting as a Hospital-ID proxy (`100%` of Switzerland missing cholesterol, `93.5%` disease prevalence).
- **External Prevalence Shift (Train Cleveland + Hungary [$\pi = 41.0\%$] → Deploy VA & Switzerland):**
  - **VA Long Beach ($\pi = 74.5\%$):** Raw mean predicted risk = `58.5%` (Recall@0.50 = `81.9%`, Brier = `0.205`) → Prior-odds recalibrated: mean risk `84.3%`, Recall `100.0%`, Brier `0.187`.
  - **Switzerland ($\pi = 93.5\%$):** Raw mean predicted risk = **`51.7%`** (**−41.8 pp shift**, Recall@0.50 = `64.3%`, Brier = `0.260`) → Prior-odds recalibrated: mean risk `94.4%`, Recall `100.0%`, Brier **`0.064`**.

### 2. `ASL-IMU-10×5` Wearable Sensor Cohort ($N = 2{,}496$, 10 Subjects, 27 Classes)
- **Neural Overconfidence & Temperature Scaling (`MLP(128, 64)`, Train S01–S06, Cal S07–S08, Test S09–S10, $n_{\text{test}} = 503$):**
  - Optimal $T = \mathbf{3.31}$.
  - **Before:** Accuracy = **`47.7%`**, Mean Top-1 Confidence = **`85.9%`** (+38.2 pp overconfident), **ECE = `0.384`**, **NLL = `3.338`**.
  - **After ($T = 3.31$):** Accuracy = **`47.7%` (identical!)**, Mean Confidence = **`52.0%`**, **ECE = `0.099` (−74.2%)**, **NLL = `1.706` (−48.9%)**.
- **Rare-Gesture Detection ($\pi = 1.9\%$, 10-Fold LOSO MLP) — Linked to Lecture 8 Clipping:**
  - `'A'` (`12.2%` clipped): AUROC `1.000`, PR-AUC `0.992`, Acc@0.5 `99.84%`.
  - `'J'` (`75.0%` clipped): AUROC `0.838`, **PR-AUC `0.203`**, Acc@0.5 `97.68%` (Prec `0.321`, Rec `0.188`).
  - `'L'` (`81.2%` clipped): AUROC `0.796`, **PR-AUC `0.210`**, Acc@0.5 `97.52%` (Prec `0.250`, Rec `0.146`).
  - `'R'` (`66.7%` clipped): AUROC `0.786`, **PR-AUC `0.107`**, Acc@0.5 `97.44%` (Prec `0.214`, Rec `0.125`).
- **Overlapping-Window Split Leakage (26 Letters → 5,040 Windows, RF):**
  - **Naive Random Window Split:** **`69.1%`** vs. **Trial-Grouped 5-Fold:** **`51.8%`** (**`+17.3 pp` leakage inflation**) vs. **Subject-Grouped 5-Fold:** `53.8%`.
- **Subgroup & Hardware Slices (LOSO):**
  - Per-subject MLP accuracy spans **`44.6%` (S02) to `55.1%` (S06)** (aggregate `50.0%`).
  - Hardware-clipping slice (RF): Unclipped **`59.4%`** vs. Clipped **`54.1%`** (**−5.3 pp penalty**).
