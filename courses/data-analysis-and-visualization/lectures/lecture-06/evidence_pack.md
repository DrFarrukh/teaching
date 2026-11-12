# Evidence Pack: Lecture 6 Forensic Bivariate Workshop

**Course:** AI-854 Data Analysis and Visualization  
**Session:** Lecture 6 Workshop (Phase 6)  
**Deliverable:** Group forensic audit sheet and written analytical refusal  
**Instructions:** Work in groups of 2 or 3. Use pen, paper, and a scientific calculator. Electronic devices are optional. You will defend your audit in Phase 7.  
**Total:** 15 marks

---

## Exhibit 1: The bivariate fingerprint table

Four bivariate datasets (n = 11 each) were evaluated by an automated reporting tool. The tool returned the following rounded summary table:

| Parameter | Dataset I | Dataset II | Dataset III | Dataset IV |
|---|---:|---:|---:|---:|
| Sample size (n) | 11 | 11 | 11 | 11 |
| Predictor mean (x̄) | 9.00 | 9.00 | 9.00 | 9.00 |
| Predictor variance (s_x²) | 11.00 | 11.00 | 11.00 | 11.00 |
| Response mean (ȳ) | 7.50 | 7.50 | 7.50 | 7.50 |
| Response variance (s_y²) | 4.13 | 4.13 | 4.13 | 4.13 |
| Sample covariance (s_xy) | 5.50 | 5.50 | 5.50 | 5.50 |
| Pearson's r | 0.816 | 0.816 | 0.816 | 0.816 |
| OLS regression line | ŷ = 3.00 + 0.50x | ŷ = 3.00 + 0.50x | ŷ = 3.00 + 0.50x | ŷ = 3.00 + 0.50x |
| R² | 0.667 | 0.667 | 0.667 | 0.667 |

*Canonical Anscombe summary, rounded to two decimals. ExPhase sample moments differ in the third decimal; the exPhase r for Dataset IV is 0.817.*

### Question 1.1 [3 marks]

Based strictly on Exhibit 1, can you determine whether any dataset violates the assumption of a linear relationship between X and Y? Explain why or why not using the definitions of \(\bar x,\bar y,s_{xy},\) and \(r\).

---

## Exhibit 2: The mystery scatter gallery

Below are verbal descriptions of four scatterplots produced by these datasets.

- **Plot A:** Ten observations lie in a tight vertical stack at \(x=8.0\) with varying \(y\) values. An 11th isolated observation sits at \((x=19.0, y=12.50)\).
- **Plot B:** A standard linear scatter with roughly homoscedastic dispersion around the line \(\hat y=3.00+0.50x\).
- **Plot C:** Ten points form a nearly perfect straight line, except for one observation at \((x=13.0, y=12.74)\) that sits far above the line.
- **Plot D:** The points lie on a smooth, symmetric, deterministic parabola with no points falling on the fitted straight line at its peak.

### Question 2.1 [4 marks]

Match each Dataset (I, II, III, IV) to its corresponding Plot (A, B, C, D). For each match, state:

1. Is the reported \(r=0.816\) a faithful representation of the underlying relationship?
2. How does Spearman's rank correlation \(\rho_s\) compare with \(0.816\) for the outlier plot and the parabolic plot?
3. What does the leverage plot teach us about using \(\rho_s\) as a universal repair?

---

## Exhibit 3: The automotive fleet audit

A historical archive of \(N=392\) production vehicles (model years 1970–1982; UCI Auto MPG, derived from EPA test records) was analysed to evaluate curb weight (\(X\), kg) versus 0–60 mph acceleration time (\(Y\), seconds).

### Table 3.1: Pooled vs stratified association

| Cohort | n | Mean weight (kg) | Mean time (s) | Covariance \(s_{xy}\) (kg·s) | Pearson \(r\) | \(p\)-value | 95% CI for \(r\) |
|---|---:|---:|---:|---:|---:|---:|---|
| **Pooled (all vehicles)** | 392 | 1350.6 | 15.54 | −443.1 | **−0.417** | \(6.6\times10^{-18}\) | [−0.495, −0.331] |
| **4-cylinder** | 199 | 1045.6 | 16.58 | +8.9 | **+0.024** | 0.737 | [−0.115, +0.163] |
| **6-cylinder** | 83 | 1452.4 | 16.25 | +186.0 | **+0.607** | \(1.2\times10^{-9}\) | [+0.451, +0.728] |
| **8-cylinder** | 103 | 1866.4 | 12.96 | +7.9 | **+0.017** | 0.861 | [−0.177, +0.210] |
| **Other (3/5-cyl)** | 7 | 1225.0 | 15.56 | +579.2 | **+0.851** | 0.015 | [+0.271, +0.978] |

*The four strata sum to 392. The “other” group has only 7 vehicles; its interval is wide and should not drive a policy conclusion. CIs use the Fisher-z transformation.*

### Question 3.1 [4 marks]

1. Apply the **law of total covariance** to Table 3.1:
   \[
   \operatorname{Cov}(X,Y)=\mathbb E[\operatorname{Cov}(X,Y\mid Z)]+\operatorname{Cov}(\mathbb E[X\mid Z],\mathbb E[Y\mid Z]).
   \]
   Identify the within-group and between-group terms, and explain why the pooled sign is negative while the local associations are non-negative. (2 marks)
2. What physical and engineering mechanism explains the negative between-group covariance? (1 mark)
3. Compute \(R^2\) for the pooled and 6-cylinder associations. Explain why a very small \(p\)-value does **not** establish a strong, useful, or causal effect. (1 mark)

---

## Exhibit 4: The consultant's memo and refusal

A fleet management memo states:

> *“The statistical evidence is conclusive (\(r=-0.417,\ p<10^{-15}\)): across our fleet, adding vehicle curb weight reliably improves acceleration performance. Therefore, adding deadweight ballast to 6-cylinder transport vehicles will assist drivers in accelerating faster onto highway on-ramps.”*

### Question 4.1 [4 marks: the formal refusal]

Write a concise, professional technical refusal (3–5 sentences) addressing the executive committee. Your response must:

1. Begin with: **“We refuse to claim that adding vehicle weight improves acceleration performance, because…”**
2. Cite the exPhase numerical contrast between the pooled and stratified associations in Table 3.1.
3. Identify engine class / engine power as the omitted confounder and explain the mechanism.
4. Distinguish a marginal association across a heterogeneous fleet from a causal effect of adding mass to a vehicle. State what evidence a causal claim would require.

---

## Data provenance

- **Dataset:** UCI Machine Learning Repository, Auto MPG (Quinlan, 1993), derived from EPA test records.
- **Coverage:** 392 complete cases, model years 1970–1982.
- **Unit of observation:** one vehicle model, not one model-year or one country.
- **Scope:** historical archive. The numbers describe these vehicles; they do not automatically transport to a current fleet.
- **Build:** all numbers in this pack are generated by `build_lecture_6.py` and stored in `outputs/results.json`.
