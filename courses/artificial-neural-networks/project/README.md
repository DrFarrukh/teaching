# SE-801 Artificial Neural Networks — Semester Project Specification

**Fall 2026 · Graduate Research & Engineering Project**

| Item | Details |
|---|---|
| **Deliverable** | **6-page IEEE 2-column conference paper** (strictly 6 pages *including* references) + reproducible PyTorch code repository + Point-by-Point Rebuttal |
| **Team Size** | **2–3 students** per team (explicit member contribution table required) |
| **Template** | IEEE Conference 2-column (`IEEEtran` LaTeX/Overleaf strongly recommended; official IEEE Word template accepted) |
| **Round-1 Draft Due** | **Sunday, 6 December 2026, 23:59 PKT** (complete 6-page paper PDF + code repository) |
| **Instructor Reviews Returned** | **Tuesday, 8 December 2026** (numbered review comments: `M1..Mn`, `m1..mn`) |
| **Final Resubmission Due** | **Friday, 11 December 2026, 23:59 PKT** (revised 6-page PDF with changes highlighted + Rebuttal Table + final code) |
| **Defense / Viva** | **Week 15 class session** (5–6 min team presentation + individual technical viva) |
| **Starter Kit** | `SE801_Project_Starter.zip` (tested `IEEEtran` LaTeX template, `rebuttal_template.md`, `pre_submission_checklist.md`) |

---

## 1. Objective & Research Philosophy

The goal of this project is to take a real, non-trivial modeling problem from raw data to a **rigorous, reproducible 6-page conference-style paper** built around a neural network architecture studied in SE-801 (MLP, CNN / ResNet / 1D-CNN, RNN / LSTM / GRU, or Attention / Transformer).

This project mirrors a real peer-reviewed conference cycle:
1. Your team submits a **complete Round-1 manuscript** and working PyTorch repository.
2. The instructor reviews every submission and issues structured, numbered reviewer comments.
3. Your team **addresses every comment**, revises the manuscript and experiments as needed, and resubmits the final paper with a **Point-by-Point Response Letter (Rebuttal Table)**.
4. Final project grades are assigned after Round-2 resubmission and individual viva.

> **Voluntary Post-Grading Conference Track:** After final course grades are locked, teams whose revised manuscripts reach publication quality may be invited to collaborate with the instructor to extend and submit the work to a peer-reviewed conference venue. Participation is **strictly voluntary** and has **zero effect on course grades**.

---

## 2. Core Technical Requirements

Your paper and repository **must** include all six pillars below. Marks reward controlled experimental evidence, mathematical clarity, and honest failure analysis — not inflated accuracy claims.

### 2.1 Problem Framing & Leakage-Free Data Split
- Define the input tensor shape, output target, task type, and why a neural architecture is justified over a trivial rule.
- Document dataset source, license, sample size, class/target distribution, and preprocessing invariants (e.g., per-window normalization fitted **only on training data**).
- Use a **domain-valid split** (subject-grouped, session-grouped, or chronological where applicable — never leak repeated subjects or future time steps across `train`, `val`, and `test`).
- Include an **automated disjointness assertion** in your code verifying zero group/ID overlap across splits.

### 2.2 Honest Baseline Under Identical Protocol
- Implement and evaluate at least **one simple baseline** (e.g., logistic/linear model, simple classical ML model, or shallow flattened MLP) on the **exact same split** and preprocessing protocol.
- Report parameter count, validation metric, and held-out test metric side-by-side with your neural models.

### 2.3 Neural Architecture & Mathematical Formulation
- Design or adapt a neural architecture aligned with SE-801:
  - **Tabular / general:** Regularized MLP / Residual MLP
  - **Images / 2D grids:** CNN / BatchNorm + ResNet blocks
  - **Time-series / sensor / audio signals:** 1D-CNN (standard or dilated), Vanilla RNN vs. LSTM / GRU, or Transformer Encoder
  - **Text / sequences:** Embedding + 1D-CNN / GRU / Multi-Head Self-Attention Encoder
- Write out the core equations (forward mapping, activation/gating/attention mechanism, loss function, regularization) and provide a **clean tensor-shape trace** for one minibatch.
- Follow reproducible PyTorch practice: fixed random seeds, `AdamW` (or justified optimizer) + LR schedule, `model.train()` / `model.eval()` discipline, and best-validation `state_dict()` checkpointing. Keep the held-out test set untouched until final evaluation.

### 2.4 Controlled Ablation Study (Minimum 2 Ablations)
Run at least **two controlled ablations** where you isolate one design choice at a time under the **exact same split, seed(s), and training budget** — for example:
- Plain deep CNN vs. Residual skip-connected CNN (gradient flow / training loss comparison)
- Normalization or regularization choice (BatchNorm vs. LayerNorm/GroupNorm, dropout, weight decay)
- Architecture comparison under matched parameter budget (e.g., 1D-CNN vs. GRU vs. compact Transformer)
- Loss function or class-imbalance handling (standard cross-entropy vs. focal / class-weighted loss)

Report multi-seed mean ± std where compute permits (at least 3 seeds for lightweight models).

### 2.5 Error Analysis & Compute / Efficiency Card
- Inspect concrete failure modes (confusion matrix, per-class/per-subgroup errors, hard examples, or calibration/overconfidence behavior).
- Include a compact **Compute & Efficiency Table** reporting:
  - Trainable parameter count
  - Saved checkpoint size (MB)
  - Inference latency (ms per sample or batch, measured with warm-up runs and `torch.no_grad()` + `torch.cuda.synchronize()` if on GPU) and hardware specification (CPU/GPU model).

### 2.6 Reproducible Code Repository
Submit a clean GitHub repository URL (or self-contained ZIP) containing:
- `README.md` with exact reproduction steps and hardware/runtime note
- `requirements.txt` (or `environment.yml`)
- Modular Python scripts or clean executed notebook(s) with relative paths (no hardcoded `/Users/...` or `C:\...`)
- Automated split-disjointness assertion and script/notebook reproducing the paper's main tables and figures.

---

## 3. Paper Structure & Formatting Rules

- **Format:** IEEE 2-column conference template (`\documentclass[conference]{IEEEtran}`).
- **Page Limit:** **Strictly 6 pages maximum, including all figures, tables, and references.** Papers exceeding 6 pages or altering template margins/font sizes will be penalized.
- **Figures & Tables:** Vector PDF/PNG at ≥300 DPI, legible font sizes inside plots (readable at 100% zoom without squinting), informative self-contained captions.
- **Recommended Section Structure:**
  1. **Abstract** (150–200 words: problem, method, key quantitative finding, main limitation)
  2. **I. Introduction** (motivation, concrete research question, numbered contributions)
  3. **II. Related Work** (concise, focused positioning — 8–15 real, verified citations; zero fabricated references)
  4. **III. Dataset & Experimental Protocol** (source, split validity, leakage checks, metrics, fixed training setup)
  5. **IV. Methodology** (baseline + proposed/compared neural architectures, math formulation, tensor shapes)
  6. **V. Results & Ablation Study** (main comparison table, ≥2 ablations, training/validation curves, compute/latency table)
  7. **VI. Error Analysis & Limitations** (what fails, why, and explicit evidence boundary / refused claim)
  8. **VII. Conclusion** (+ brief **Author Contributions** & **AI Assistance Disclosure** note before References)
  9. **References** (IEEE style, real verified DOIs/venues)

---

## 4. Submission, Review & Rebuttal Workflow

| Stage | Deadline | Required Deliverables |
|---|---|---|
| **Round 1: Full Draft** | **Sun 6 Dec 2026, 23:59 PKT** | `SE801_Project_TeamXX_Draft.pdf` (6-page IEEE PDF) + link/ZIP of working PyTorch code repo. Must be a **complete** paper (not an outline or half-finished draft). |
| **Instructor Review** | **Tue 8 Dec 2026** | Instructor returns a structured review form with numbered Major (`M1, M2, ...`) and Minor (`m1, m2, ...`) comments. |
| **Round 2: Final Package** | **Fri 11 Dec 2026, 23:59 PKT** | 1. `SE801_Project_TeamXX_Final.pdf` (clean 6-page IEEE PDF)<br>2. `SE801_Project_TeamXX_Highlighted.pdf` (same paper with revisions highlighted in **blue** or `latexdiff`)<br>3. `SE801_Project_TeamXX_Rebuttal.pdf` (Point-by-Point Response Table addressing **every** `M` and `m` comment)<br>4. Final updated code repository link / ZIP |
| **Defense & Viva** | **Week 15 Class** | 5–6 minute team presentation (max 6 slides) + 2–3 minutes of individual technical questioning per member. |

### Rebuttal Table Format (Required in Round 2)
Every reviewer comment must appear as its own row:

| Comment ID | Reviewer Concern (Quoted / Summarized) | Exact Action Taken | Location in Revised Paper |
|---|---|---|---|
| `M1` | Missing subject-grouped split check | Added `assert` check in `src/splits.py` and re-ran all models across 3 seeds | Section III-B, Table II (p. 4) |
| `m1` | Axis labels unreadable in Fig. 2 | Re-exported at 300 DPI with 10 pt font | Fig. 2 (p. 5) |

---

## 5. Grading Rubric (100%)

| Component | Weight | What Earns Full Credit |
|---|---:|---|
| **Round-1 Draft Completeness & Quality** | **25%** | Submitted on time; strictly ≤6 IEEE pages; real experiments + baseline + neural model + ablations already executed (not placeholders). |
| **Final Revised Paper & Rebuttal Quality** | **50%** | Technical validity, mathematical rigor, controlled ablations, error analysis, compute table, visual polish, and **complete, honest resolution of every `M`/`m` reviewer comment** clearly mapped in the Rebuttal Table and highlighted PDF. |
| **Reproducible Code Repository** | **15%** | Clean structure, relative paths, fixed seeds, automated split-disjointness assertion, runnable training/eval scripts matching reported paper numbers. |
| **Defense & Individual Technical Viva** | **10%** | Clear 5–6 min talk; every team member can independently explain equations, code, splits, ablations, and failure modes. |

> **Authorship Rule:** Individual grades may be adjusted based on the **Author Contribution Table** and **Individual Viva**. Inability to explain equations, figures, or code credited to you is treated as lack of authorship.

---

## 6. Course Policies

### AI Assistance Policy
You may use AI tools for debugging, refactoring, LaTeX formatting, and prose polishing, provided you include a brief **AI Assistance Disclosure** before the References stating what tools were used and how you verified outputs. **Strictly prohibited:** fabricated data, fabricated experiments, fabricated citations/DOIs, or unverified text you cannot defend in the viva. Any fabricated reference or result incurs an automatic zero on the paper component.

### Dual-Enrolled Students (SE-801 + AI-854)
If a student is enrolled in both SE-801 (ANN) and AI-854 (DAV):
- Choosing **separate datasets and topics** is strongly recommended.
- Reusing a raw dataset/domain across both courses is permitted **only with prior written instructor approval** and requires **strictly separate research questions, separate codebases, zero recycled text, and zero recycled figures** (ANN focuses on neural architecture, math, ablations, and efficiency; DAV focuses on data forensics, visual storytelling, and decision evaluation).
