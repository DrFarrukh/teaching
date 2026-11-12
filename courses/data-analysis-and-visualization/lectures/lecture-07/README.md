# Lecture 7 · What does a regression model actually allow us to claim?

**Ordinary least squares, residual diagnostics, and physical transformations.**

This complete three-hour package teaches OLS regression from first principles: the normal equations, residual orthogonality, the sum-of-squares decomposition, the four classic diagnostic plots, leverage, Cook's distance, and a physics-grounded transformation (\( \text{MPG} \to \text{GPM} = 100/\text{MPG} \)) that repairs a curved residual pattern.

## Start here

- [PowerPoint slides](deliverables/lecture_7_slides.pptx) · [PDF slides](deliverables/lecture_7_slides.pdf)
- [Executed notebook](lecture_7_executed.ipynb) · [Open in Colab](https://colab.research.google.com/github/DrFarrukh/teaching/blob/main/courses/data-analysis-and-visualization/lectures/lecture-07/lecture_7_executed.ipynb)
- [Live notebook](lecture_7_live.ipynb)
- [Student guide](STUDENT_GUIDE.md) · [Evidence pack](evidence_pack.md)
- [Lecture plan](LECTURE_PLAN.md) · [Board plan](board_plan.md)

For local use, install `requirements.txt` and `requirements-deck.txt`, launch Jupyter from this folder, and run the notebook cells in order. Saved outputs remain available in the executed copy.

## What the lecture covers

1. Deriving the OLS normal equations by minimising the residual sum of squares.
2. Proving \(\sum e_i = 0\), \(\sum x_i e_i = 0\), and \(\text{TSS} = \text{ESS} + \text{RSS}\).
3. Reading the four fundamental diagnostic plots: residuals versus fitted, normal Q–Q, scale–location, and residuals versus leverage.
4. Why \(\text{MPG} \sim \text{weight}\) violates the linearity assumption, and how \(\text{GPM} = 100/\text{MPG}\) repairs it.
5. Leverage \(h_{ii}\), standardised residuals, and Cook's distance.
6. Confidence intervals versus prediction intervals.
7. A model-autopsy workshop: diagnosing an unseen regression exhibit and writing a defensible claim.

## Package contents

| File or folder | Purpose |
|---|---|
| `LECTURE_PLAN.md` | Master pedagogical plan: story, outcomes, timed sequence, derivations and rubrics. |
| `board_plan.md` | Chalkboard layout and proofs for Panels 1–4. |
| `evidence_pack.md` | Student handout for the model-autopsy workshop. |
| `STUDENT_GUIDE.md` | Student study guide, mathematical reference card and Python code reference. |
| `data/vehicles_efficiency.csv` | Curated historical vehicle dataset (\(N = 392\)) with weight, power, displacement, acceleration, MPG and GPM. |
| `outputs/results.json` | Audited coefficients and influence statistics. |
| `outputs/figures/` | Diagnostic plots, the MPG-to-GPM repair, interval comparisons and Cook's-distance stems. |
| `outputs/equations/` | Transparent equation images used by the deck. |
| `deliverables/lecture_7_slides.pptx` | Current 38-slide teaching deck. |
| `deliverables/lecture_7_slides.pdf` | PDF export for review and classroom backup. |
| `lecture_7_live.ipynb` | Clean instructor demonstration notebook. |
| `lecture_7_executed.ipynb` | Reference notebook executed from start to finish with visible outputs. |
| `requirements.txt` | Python dependencies for the analysis. |
| `requirements-deck.txt` | Dependencies used to rebuild the slide deck. |

## Deck design

The deck follows the Lecture 6 visual system:

- white background, one blue theme, flat panels, no gradients or rounded cards;
- 31 pt titles, 19 pt body text, 15 pt supporting text;
- native-looking, high-resolution equations generated from LaTeX-style source;
- one idea per slide, with detailed explanation in the speaker notes;
- the four-panel diagnostic figure split into an overview plus two zoom slides;
- a footer with the deck title and page number on every content slide.

## Data provenance and scope

- **Dataset:** UCI Machine Learning Repository, Auto MPG (Quinlan, 1993), derived from EPA test records.
- **Coverage:** 392 complete cases, model years 1970–1982.
- **Unit of observation:** one vehicle model.
- **Scope warning:** this is a historical archive, not a current production fleet. The regression mechanics are teachable; the fitted numbers do not automatically transport to today's vehicles.

## License and reuse

Teaching materials © Dr. Farrukh Qureshi. The Auto MPG dataset is distributed by the UCI Machine Learning Repository; cite Quinlan (1993) and the repository. Figures and tables in this package may be reused for this course with attribution.
