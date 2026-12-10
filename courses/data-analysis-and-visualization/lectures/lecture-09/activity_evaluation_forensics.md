# Lecture 9 In-Class Workshop: The Threshold & Forensics Hearing (12 Minutes)

**Format:** Work in pairs or trios (no laptop required; use one notebook sheet).  
**Role:** You are a conference reviewer auditing a submitted 6-page AI-854 IEEE paper before Round-1 decisions.

---

## Choose ONE Submitted Paper to Audit

### Case A — Multi-Hospital Cardiac Triage Classifier (Clinical Track)
Authors pooled four hospitals ($N = 920$, overall disease prevalence $\pi = 55.3\%$) and trained a 200-tree Gradient Boosted Decision Tree (`GBDT`) with missingness indicators (`Chol_missing`). Their Abstract claims: *"Our GBDT model achieves strong clinical discrimination and high accuracy across hospitals, including 85.4% accuracy on the Swiss cohort."*

**Audited Tables from the Reviewer Check (Cost Matrix: $C_{FP} = \$1{,}000$ unnecessary test; $C_{FN} = \$5{,}000$ missed cardiac event):**

| Strategy / Model | AUROC | ECE ↓ | Cost @ $t = 0.50$ | Cost @ Bayes $t^*$ |
|---|---:|---:|---:|---:|
| Treat Everyone (Zero-ML Baseline) | — | — | $\$447/\text{pt}$ | $\$447/\text{pt}$ |
| GBDT (Authors' Uncalibrated Model) | 0.694 | 0.137 | $\$961/\text{pt}$ | $\$538/\text{pt}$ |
| Logistic Regression (Simple Baseline) | 0.771 | 0.052 | $\$764/\text{pt}$ | $\$415/\text{pt}$ |

- **Hospital-Slice Check (Pooled LogReg AUROC = 0.771):** Cleveland `0.715`, Hungary `0.689`, VA Long Beach `0.633`, **Switzerland `0.505`** (yet Switzerland Accuracy@0.50 = `90.2%`, and `100%` of Switzerland rows have `Chol_missing = 1` with `93.5%` disease prevalence).

---

### Case B — Edge-AI Wearable Rare-Gesture & Fault Alert System (EE / CS Track)
Authors recorded 1,260 gesture trials across 10 users (26 letters + `NonGesture`, each target letter prevalence $\pi \approx 1.9\%$). They sliced each 1.8 s trial into **4 overlapping windows** (5,040 windows total), applied a **random 80/20 train/test split**, and trained a deep `MLP(128, 64)`. Their Abstract claims: *"Our deep model achieves 69.1% multi-class accuracy, 97.5% accuracy (0.80 AUROC) on Letter 'L' detection, and 85.9% average prediction confidence — ready for real-time assistive deployment."*

**Audited Evidence from the Reviewer Check:**
- **Split Audit (26 letters):** Random window split = **`69.1%`** vs. Trial-grouped split = **`51.8%`**.
- **Calibration Audit (Unseen users S09–S10):** True Top-1 accuracy = **`47.7%`**, Raw MLP mean confidence = **`85.9%`** (`ECE = 0.384`); after Temperature Scaling ($T = 3.31$ on S07–S08): accuracy = **`47.7%`**, mean confidence = **`52.0%`** (`ECE = 0.099`).
- **Rare-Class Audit (Letter `'L'`, $\pi = 1.92\%$, `81.2%` gyro-clipped):** Accuracy@0.5 = `97.5%`, AUROC = `0.796`, **PR-AUC = `0.210`**, Precision@0.5 = `0.250`, Recall@0.5 = `0.146`.
- **Operational Cost Matrix (Assistive Emergency Trigger):** False alarm cost $C_{FP} = 1$ unit; missed real trigger cost $C_{FN} = 9$ units.

---

## Your Deliverable: 4-Part Conference Reviewer Verdict (1 Page)

Answer concisely in bullet points:

1. **Bayes Optimal Threshold & Baseline Gate**
   - Compute $t^* = \frac{C_{FP}}{C_{FP} + C_{FN}}$ for your chosen case.
   - For Case A: Why does deploying the authors' GBDT at $t = 0.50$ (or even at $t^*$) **cause net harm** compared to "Treat Everyone"?
   - For Case B: Why is firing an alert at default $t = 0.50$ (or `confidence > 0.80`) broken both in **cost** and in **calibration**?

2. **Two Hidden Forensics Failures**
   - Name the **two biggest post-model failures** concealed by the authors' headline metrics (choose from: *overconfidence / miscalibration, shortcut learning, subgroup AUROC collapse, PR-AUC false-alarm flood, overlapping-window split leakage*).
   - Explain in 1–2 sentences **how** each failure distorted the headline metric.

3. **Major Reviewer Comment (`M1`)**
   - Write one crisp, enforceable conference review comment (`M1`) specifying the exact **repair** and **diagnostic figure** required before acceptance (e.g., Decision Curve, Reliability Diagram + Temperature/Platt scaling, PR curve, grouped split, or site-sliced AUROC).

4. **Mandatory Refused Claim**
   - Complete this exact sentence for the authors' Section VI:
     > *"Even with our cleaned dataset and best model, this evidence does **not** support claiming that..."*

---

## Semester Project Action (Due Sunday, 6 December 2026, 23:59 PKT)

Before submitting your **Round-1 6-Page IEEE Draft**, run this exact audit on your own Section V (*Results, Decision Analysis & Subgroup Audit*):
- Does your paper compare your ML/DL/DGM model against a **simple baseline** on a **leakage-free split**?
- Did you include a **decision-aware evaluation** (cost threshold / Decision Curve / PR vs. ROC / calibration check)?
- Did you include a **subgroup or error-slice audit** showing where your model fails unevenly?
