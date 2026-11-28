# AI-854 (DAV) — Pre-Submission Checklist

Verify every box before submitting **Round 1 (Sun 6 Dec, 23:59 PKT)** and **Round 2 (Fri 11 Dec, 23:59 PKT)**.

## Formatting & Page Limit
- [ ] IEEE 2-column conference format (`IEEEtran`), standard font sizes and margins untouched.
- [ ] **Strictly ≤ 6 pages including all figures, tables, and references.**
- [ ] 3–5 principal figures exported at ≥ 300 DPI (or vector PDF), readable labels, honest axes (zero-based bars, explicit units and denominators), self-contained captions.
- [ ] Every citation is a real, verified publication (zero fabricated papers or DOIs).

## Data Forensics & Analytical Rigor
- [ ] Data source, license, target population vs. sampling frame, and missingness/artifact audit documented (Lecture 8 Collection Sheet integrated).
- [ ] Cleaning row-reconciliation log shows exact rows kept/dropped at every step.
- [ ] Leakage-free split (grouped or chronological where applicable); all scalers/imputers/DGM augmenters fitted on train only.
- [ ] Honest simple baseline compared against ML/DL/DGM model on the exact same split.
- [ ] Decision-aware evaluation included (PR/ROC under imbalance, cost-weighted threshold, residual diagnostics, or subgroup error audit — not raw accuracy alone).
- [ ] Dedicated Limitations, Ethics & **explicit Refused Claim** subsection included.

## Code & Authorship
- [ ] Repository runs cleanly with relative paths, fixed seeds, and reproduces every figure/table in the paper.
- [ ] Author Contributions table and AI Assistance Disclosure included before References.
- [ ] Every team member can independently defend the claim, figures, models, and refused claim in the Week 15 viva.

## Round-2 Only (Due Fri 11 Dec, 23:59 PKT)
- [ ] `AI854_Project_TeamXX_Final.pdf` (clean black text, ≤ 6 pages).
- [ ] `AI854_Project_TeamXX_Highlighted.pdf` (revisions highlighted in blue, ≤ 6 pages).
- [ ] `AI854_Project_TeamXX_Rebuttal.pdf` (every single `M` and `m` comment addressed with exact section/page).
- [ ] Updated code repository reflecting any new checks or figures requested in review.
