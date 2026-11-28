# SE-801 (ANN) — Pre-Submission Checklist

Verify every box before submitting **Round 1 (Sun 6 Dec, 23:59 PKT)** and **Round 2 (Fri 11 Dec, 23:59 PKT)**.

## Formatting & Page Limit
- [ ] IEEE 2-column conference format (`IEEEtran`), standard font sizes and margins untouched.
- [ ] **Strictly ≤ 6 pages including all figures, tables, and references.**
- [ ] All figures ≥ 300 DPI (or vector PDF), readable at 100% zoom, with informative captions.
- [ ] Every citation is a real, verified publication (zero fabricated papers or DOIs).

## Experimental & Technical Rigor
- [ ] Domain-valid split (subject/session/time-safe) verified by an automated disjointness `assert` in code.
- [ ] All normalization/preprocessing fitted strictly on training data.
- [ ] Simple/non-neural or shallow baseline trained and evaluated on the exact same split.
- [ ] Core architecture equations and minibatch tensor-shape trace included.
- [ ] At least **2 controlled ablations** under matched splits, seeds, and budget.
- [ ] Error analysis + explicit **evidence boundary / refused claim** included.
- [ ] Compute/efficiency table included (trainable params, checkpoint MB, warm-up-excluded latency + hardware).

## Code & Authorship
- [ ] Repository runs with relative paths (no hardcoded local paths), fixed seeds, and `requirements.txt`.
- [ ] Author Contributions table and AI Assistance Disclosure included before References.
- [ ] Every team member can independently explain the equations, splits, ablations, and code in the Week 15 viva.

## Round-2 Only (Due Fri 11 Dec, 23:59 PKT)
- [ ] `SE801_Project_TeamXX_Final.pdf` (clean black text, ≤ 6 pages).
- [ ] `SE801_Project_TeamXX_Highlighted.pdf` (revisions highlighted in blue, ≤ 6 pages).
- [ ] `SE801_Project_TeamXX_Rebuttal.pdf` (every single `M` and `m` comment addressed with exact section/page).
- [ ] Updated code repository reflecting any new experiments requested in review.
