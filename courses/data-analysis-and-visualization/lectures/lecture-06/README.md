# Lecture 6 · Association foundations: what moves together?

**Do two variables move together — and what hidden structure can reverse that claim?**

Covariance, Pearson's \(r\), Spearman's \(\rho\), Anscombe's quartet, Simpson's paradox, and the discipline of refusing an unsupported claim.

This package contains a 180-minute instructional block: board derivations, paired hand calculation, live Pandas/DuckDB work, a forensic evidence workshop, and Research Clinic 1. The empirical case is a 392-vehicle historical archive (UCI Auto MPG, 1970–1982).

## Start here

- [PowerPoint slides](deliverables/lecture_6_slides.pptx) · [PDF slides](deliverables/lecture_6_slides.pdf)
- [Executed notebook](lecture_6_executed.ipynb) · [Open in Colab](https://colab.research.google.com/github/DrFarrukh/teaching/blob/main/courses/data-analysis-and-visualization/lectures/lecture-06/lecture_6_executed.ipynb)
- [Live notebook](lecture_6_live.ipynb)
- [Student guide](STUDENT_GUIDE.md) · [Evidence pack](evidence_pack.md)
- [Lecture plan](LECTURE_PLAN.md) · [Board plan](board_plan.md)
- [Sources](sources.md) · [Validation](VALIDATION.md)

For local use, install `requirements.txt`, launch Jupyter from this folder, and run the notebook cells in order. Saved outputs remain available in the executed copy.

## What the lecture covers

1. The trap of the summary metric: six numbers do not determine a scatterplot.
2. Covariance from signed deviation products, and the \(n-1\) denominator.
3. Pearson's \(r\), the Cauchy–Schwarz bound, and affine invariance.
4. Curvature: MPG versus GPM, and why the same 100 kg does not give the same MPG gain.
5. Spearman's \(\rho\) as a diagnostic, not a universal cure.
6. Simpson's paradox and the law of total covariance.
7. A live fleet audit in Pandas and DuckDB, pooled versus stratified.
8. A forensic evidence workshop and a written technical refusal.
9. Research Clinic 1: anchor papers, open data, a reproducible baseline, and a vulnerability to audit.

## Package contents

| File or folder | Purpose |
|---|---|
| `LECTURE_PLAN.md` | Master teaching plan: story, outcomes, timed sequence, board derivations, dataset specification, assessment. |
| `board_plan.md` | Four board panels with the mathematics and honest caveats. |
| `evidence_pack.md` | Student handout for the forensic evidence workshop. |
| `STUDENT_GUIDE.md` | Formula card, fleet table, code workflows, protocol, sentence frames, glossary. |
| `sources.md` | References and data provenance. |
| `VALIDATION.md` | What was checked and the expected numbers. |
| `data/vehicles_efficiency.csv` | 392 complete vehicle cases with weight, power, displacement, acceleration, MPG, GPM and origin. |
| `data/anscombe_quartet.csv` | Canonical Anscombe data (4 × 11 observations). |
| `outputs/results.json` | Single source of truth for every number used in the deck and documents. |
| `outputs/figures/` | Eleven publication-quality figures (PNG and SVG). |
| `deliverables/lecture_6_slides.pptx` | Current 37-slide deck with speaker notes. |
| `deliverables/lecture_6_slides.pdf` | PDF export for review and classroom backup. |
| `lecture_6_live.ipynb` | Clean demonstration notebook. |
| `lecture_6_executed.ipynb` | Executed reference notebook with visible outputs. |
| `requirements.txt` | Python dependencies for running the notebook. |

## Key numbers

- Anscombe: \(r \approx 0.816\) for all four datasets; \(\rho = 0.818, 0.691, 0.991, 0.500\).
- \(r(\text{weight}, \text{MPG}) = -0.832\); \(\rho = -0.876\).
- \(r(\text{weight}, \text{GPM}) = +0.885\).
- Pooled weight–acceleration: \(r = -0.417\), \(\operatorname{cov} = -443.1\) kg·s, \(R^2 = 0.174\).
- Within-class covariance \(+54.5\); between-class covariance \(-497.5\) (9.1× larger, opposite sign).
- Six-cylinder: \(r = +0.607\), 95% CI \([+0.451, +0.728]\).
- Same 100 kg: +6.2 MPG at 800 kg, +0.6 MPG at 2,300 kg.

## Data provenance and scope

- **Dataset:** UCI Machine Learning Repository, Auto MPG (Quinlan, 1993), derived from EPA test records.
- **Coverage:** 392 complete cases, model years 1970–1982.
- **Unit of observation:** one vehicle model.
- **Scope warning:** this is a historical archive, not a current production fleet. The mechanism is teachable; the numbers do not automatically transport to today's vehicles.

See `sources.md` for citations.

## License and reuse

Teaching materials © Dr. Farrukh Qureshi. The Auto MPG dataset is distributed by the UCI Machine Learning Repository; cite Quinlan (1993) and the repository. Figures and tables in this package are generated from `outputs/results.json` and may be reused for this course with attribution.
