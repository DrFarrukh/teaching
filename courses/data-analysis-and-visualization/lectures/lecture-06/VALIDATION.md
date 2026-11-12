# Validation Report — Lecture 6

**Build date:** 4 November 2026  
**Working directory:** this lecture folder (`lecture-06`)

## What was rebuilt

- `outputs/results.json` — all key numbers, recomputed from `data/vehicles_efficiency.csv` and `data/anscombe_quartet.csv`.
- `outputs/figures/` — 11 figures, each saved as PNG (300 dpi) and SVG.
- `deliverables/lecture_6_slides.pptx` — 37 slides, 16:9, with speaker notes.
- `deliverables/lecture_6_slides.pdf` — exported from PowerPoint for review.
- `lecture_6_live.ipynb` and `lecture_6_executed.ipynb` — rebuilt and executed.
- Supporting documents updated: `LECTURE_PLAN.md`, `board_plan.md`, `evidence_pack.md`, `STUDENT_GUIDE.md`, `README.md`.
- Added: `sources.md`, `requirements.txt`.

## Numerical checks

| Check | Expected | Observed |
|---|---:|---:|
| Anscombe I r / ρ | 0.816 / 0.818 | 0.816 / 0.818 |
| Anscombe II r / ρ | 0.816 / 0.691 | 0.816 / 0.691 |
| Anscombe III r / ρ | 0.816 / 0.991 | 0.816 / 0.991 |
| Anscombe IV r / ρ | 0.817 / 0.500 | 0.817 / 0.500 |
| r(weight, MPG) | −0.832 | −0.832 |
| ρ(weight, MPG) | −0.876 | −0.876 |
| r(weight, GPM) | +0.885 | +0.885 |
| Pooled weight–accel r | −0.417 | −0.417 |
| Pooled weight–accel cov | −443.1 | −443.1 |
| Pooled R² | 0.174 | 0.174 |
| 4-cyl r | +0.024 | +0.024 |
| 6-cyl r | +0.607 | +0.607 |
| 8-cyl r | +0.017 | +0.017 |
| Other (3/5) r | +0.851 | +0.851 |
| Within covariance | +54.5 | +54.5 |
| Between covariance | −497.5 | −497.5 |
| Between / within ratio | 9.1× | 9.1× |
| MPG gain at 800 kg | +6.2 | +6.2 |
| MPG gain at 2,300 kg | +0.6 | +0.6 |
| Origin-mean r | −0.868 | −0.868 |

## Consistency checks

- [x] The pooled row (392) equals the sum of the four strata (199 + 83 + 103 + 7).
- [x] The within/between decomposition adds to the pooled covariance (up to rounding).
- [x] The deck uses the all-392 pooled value (−0.417, −443.1), not the 385-only value (−0.431, −460.2).
- [x] The 4- and 8-cylinder confidence intervals are reported as including zero.
- [x] The 6-cylinder interval excludes zero.
- [x] Robinson's example is labelled **illiteracy**, not literacy.
- [x] The ecological-fallacy slide reports the actual origin-mean r (−0.868), not −0.95.
- [x] The deck does not claim a strong positive within-class association in every class.
- [x] The deck does not call MPG ∝ 1/M deterministic.
- [x] The deck does not describe GPM as “F = ma.”
- [x] The deck distinguishes statistical significance from effect size and causation.
- [x] The closing slide does not announce a stale Assignment 1 deadline.
- [x] Timing totals 180 minutes: 20 + 35 + 10 + 15 + 25 + 30 + 25 + 10 + 10.

## Deck checks

- Slide count: **37**.
- Aspect ratio: **16:9** (13.333 × 7.5 in).
- Every content slide has a title, footer, and page number.
- No “ACT” section dividers or ACT labels remain.
- White background, square edges, one blue theme, no shaded cards.
- Formula blocks are editable PowerPoint equations (OMML), not text approximations.
- Speaker notes are present on every slide.
- All figures have alt text.
- Images were rendered to PDF/PNG and inspected for overflow and collisions.
- Known fixes applied: removed the ACT dividers/kickers and teacher-facing prompts (“reveal”, “interpret”, “predict then reveal”), converted the formula blocks to OMML, removed rounded/shaded boxes, increased type sizes, and recoloured all figures to the blue/grey family.

## Notebook checks

- The live notebook runs from this lecture folder with `data/...` paths.
- The executed notebook contains outputs for every code cell.
- Key printed values match `outputs/results.json`:
  - covariance and Pearson r for weight–GPM;
  - Pearson vs Spearman for MPG and GPM;
  - pooled vs stratified weight–acceleration;
  - within/between decomposition;
  - marginal 100 kg table;
  - origin aggregation.

## Known limitations

- The Auto MPG dataset is historical (1970–1982); claims about current vehicles require current data.
- The “other” stratum has only 7 vehicles; its correlation is unstable and should not drive a policy conclusion.
- The marginal MPG exercise is an illustrative calculation from a fitted GPM model, not a causal dose-response estimate.
- The Anscombe summary is the canonical rounded table; exPhase sample moments differ in the third decimal.
- The deck’s confidence intervals use the Fisher-z normal approximation; they are teaching intervals, not a substitute for a full regression analysis.

## Reproduction

This published copy contains the reproduced figures, results and executed notebook. The authoring build scripts are kept in the course workspace; students can rerun `lecture_6_live.ipynb` from this folder with `requirements.txt` installed.
