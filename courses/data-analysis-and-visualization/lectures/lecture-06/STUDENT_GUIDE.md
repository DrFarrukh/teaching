# Student Study Guide: Lecture 6 (Association Foundations)

**Course:** AI-854 Data Analysis and Visualization  
**Session:** Lecture 6 — Association Foundations: What Moves Together, What Misleads, and What Can We Claim?  
**Instructor:** Dr. Farrukh Qureshi

---

## 1. Core mathematical reference

### 1.1 Sample covariance

For paired observations \((x_i,y_i)\),

\[
s_{xy}=\frac{1}{n-1}\sum_{i=1}^n (x_i-\bar x)(y_i-\bar y)
=\frac{1}{n-1}\left(\sum x_i y_i-n\bar x\bar y\right).
\]

- **Units:** \(\operatorname{unit}(X)\times\operatorname{unit}(Y)\), e.g. kg·GPM.
- **Direction:** positive when quadrants I and III dominate; negative when II and IV dominate.
- **Not strength:** covariance depends on scale and cannot be compared across studies without standardisation.

### 1.2 Pearson's correlation

\[
r=\frac{s_{xy}}{s_x s_y}
=\frac{\sum (x_i-\bar x)(y_i-\bar y)}
{\sqrt{\sum (x_i-\bar x)^2}\sqrt{\sum (y_i-\bar y)^2}}.
\]

- **Bound:** \(-1\le r\le +1\) (Cauchy–Schwarz).
- **Affine invariance:** \(r(aX+b,cY+d)=\operatorname{sign}(ac)\,r(X,Y)\) for \(a,c\ne0\).
- **Geometric meaning:** \(r=\cos\theta\), where \(\theta\) is the angle between the centered vectors.
- **Limitation:** measures **linear** association; \(r=0\) does not mean independence.

### 1.3 Spearman's rank correlation

Replace values with ranks \(R_i=\operatorname{rank}(x_i)\), \(S_i=\operatorname{rank}(y_i)\). For untied ranks,

\[
\rho_s=1-\frac{6\sum d_i^2}{n(n^2-1)},\qquad d_i=R_i-S_i.
\]

- **Invariant** to strictly increasing transformations of either variable.
- **Ties:** use midranks; the shortcut formula is exPhase only without ties.
- **Not a universal repair:** a parabola gives \(\rho=0.691\); a leverage stack gives \(\rho=0.500\).
- **Not a nonlinearity test:** it measures monotone order, not linearity.

### 1.4 Law of total covariance

For a stratifying variable \(Z\),

\[
\operatorname{Cov}(X,Y)
=\mathbb E[\operatorname{Cov}(X,Y\mid Z)]
+\operatorname{Cov}(\mathbb E[X\mid Z],\mathbb E[Y\mid Z]).
\]

- **Within term:** the average local association.
- **Between term:** the association of the group means.
- **Reversal:** if the between term is larger in magnitude and opposite in sign, the pooled association can reverse.

---

## 2. The Anscombe lesson

| Dataset | r | ρ | Geometry |
|---|---:|---:|---|
| I | 0.816 | 0.818 | Linear scatter |
| II | 0.816 | 0.691 | Symmetric parabola |
| III | 0.816 | 0.991 | Ten points on a line; one outlier |
| IV | 0.817 | 0.500 | Vertical stack; one leverage point |

**Rule:** plot the raw scatter before computing or reporting a correlation. The summary is a projection, not the data.

---

## 3. The fleet audit in one table

**Data:** UCI Auto MPG, 392 complete cases, model years 1970–1982, derived from EPA test records. One row = one vehicle model.

| Cohort | n | Mean weight (kg) | Mean 0–60 (s) | Cov (kg·s) | r | 95% CI |
|---|---:|---:|---:|---:|---:|---|
| Pooled | 392 | 1350.6 | 15.54 | −443.1 | −0.417 | [−0.495, −0.331] |
| 4-cyl | 199 | 1045.6 | 16.58 | +8.9 | +0.024 | [−0.115, +0.163] |
| 6-cyl | 83 | 1452.4 | 16.25 | +186.0 | +0.607 | [+0.451, +0.728] |
| 8-cyl | 103 | 1866.4 | 12.96 | +7.9 | +0.017 | [−0.177, +0.210] |
| Other (3/5-cyl) | 7 | 1225.0 | 15.56 | +579.2 | +0.851 | [+0.271, +0.978] |

**Decomposition:**

\[
-443.1 = \underbrace{+54.5}_{\text{within}} + \underbrace{-497.5}_{\text{between}}.
\]

The between term is 9.1× larger and has the opposite sign. The pooled negative sign is a composition effect: heavier classes carry more power and accelerate faster. It is not evidence that adding ballast to a fixed car improves acceleration.

**Effect size:** pooled \(R^2=0.174\); 6-cylinder \(R^2=0.369\). Tiny p-values do not make a claim large or causal.

---

## 4. The same 100 kg is not the same gain

Fitted GPM model (illustrative): \(\text{GPM}\approx-0.380+0.003822\times\text{weight}\).

| Starting weight | MPG gain from removing 100 kg |
|---:|---:|
| 800 kg | +6.2 |
| 1,000 kg | +3.6 |
| 1,500 kg | +1.4 |
| 2,000 kg | +0.8 |
| 2,300 kg | +0.6 |

A constant marginal effect is incompatible with the reciprocal relation between MPG and weight.

---

## 5. Essential computational workflows

### 5.1 Pandas

```python
import numpy as np
import pandas as pd

df = pd.read_csv("data/vehicles_efficiency.csv")
df["class"] = np.where(
    df["cylinders"].isin([4, 6, 8]),
    df["cylinders"].astype(str),
    "other"
)

# Pearson vs Spearman
r_mpg = df["weight_kg"].corr(df["mpg"])                    # -0.8322
rho_mpg = df["weight_kg"].corr(df["mpg"], method="spearman")  # -0.8756

# Linearised physical metric
r_gpm = df["weight_kg"].corr(df["gpm_100m"])               # +0.8851

# Pooled vs stratified
r_pool = df["weight_kg"].corr(df["acceleration_s"])        # -0.4168
strat = df.groupby("cylinders").apply(
    lambda g: g["weight_kg"].corr(g["acceleration_s"])
)
print(strat)
```

### 5.2 DuckDB SQL

```sql
SELECT cylinders,
       COUNT(*) AS n,
       ROUND(AVG(weight_kg), 1) AS mean_wt,
       ROUND(AVG(acceleration_s), 2) AS mean_acc,
       ROUND(COVAR_SAMP(weight_kg, acceleration_s), 2) AS cov,
       ROUND(CORR(weight_kg, acceleration_s), 3) AS r
FROM 'data/vehicles_efficiency.csv'
WHERE cylinders IN (4, 6, 8)
GROUP BY cylinders
ORDER BY cylinders;
```

### 5.3 Total covariance decomposition

```python
N = len(df)
mx, my = df["weight_kg"].mean(), df["acceleration_s"].mean()

within = sum(
    (len(g) - 1) * g["weight_kg"].cov(g["acceleration_s"])
    for _, g in df.groupby("class")
) / (N - 1)

between = sum(
    len(g) * (g["weight_kg"].mean() - mx) * (g["acceleration_s"].mean() - my)
    for _, g in df.groupby("class")
) / (N - 1)

print(within, between, within + between)
# +54.46  -497.54  -443.08
```

---

## 6. The five-step association protocol

1. **Plot** the raw scatter. Look for curvature, clusters, leverage, and empty regions.
2. **Compare** Pearson \(r\) and Spearman \(\rho\). A large gap is a clue, not a verdict.
3. **Align** the metric with the mechanism (e.g. GPM = 100/MPG) only when you can justify the transformation.
4. **Stratify** by known confounders; decompose within and between.
5. **Scope** the claim: unit of observation, population, design, effect size, and interval. Use causal language only with causal evidence.

---

## 7. Sentence frames for a technical refusal

> “We refuse to claim that ______, because the pooled association is \(r=\) ____ (\(n=\) ____).”

> “When conditioned on ______, the association is ______ (e.g. \(r=\) ____ in ______).”

> “The mechanism is ______, not ______.”

> “A causal claim would require ______, which these observational data cannot provide.”

---

## 8. Common mistakes to avoid

1. **“r = 0 means independence.”** False. A parabola can have \(r=0\).
2. **“A high r proves linearity.”** False. Anscombe II has \(r=0.816\) and is curved.
3. **“Spearman fixes all outliers.”** False. It fixes monotone outliers, not leverage stacks or non-monotone curves.
4. **“p < 0.001 means a strong effect.”** False. With large n, tiny p-values are easy; report \(R^2\) and the interval.
5. **“The pooled correlation describes a car.”** False. It can describe the composition of classes.
6. **“The data are current.”** False. This archive covers 1970–1982 vehicles.
7. **“Correlation proves causation.”** False. Confounding, reverse causation, and selection remain live alternatives.

---

## 9. Research Clinic 1 (Milestone 1)

**Due:** Week 8, one-page memo.

Include:

1. **Anchor papers:** 2–3 peer-reviewed papers with open data.
2. **Dataset:** source, license, unit of observation, sample size, missingness.
3. **Baseline:** one reported result you can reproduce.
4. **Challenge:** one methodological vulnerability you can audit — aggregation, confounding, outliers, non-linearity, or range restriction.
5. **Claim boundary:** what the data can and cannot support.

**Four gates:** reputable anchor; open, cleanable data; concrete baseline; vulnerability to audit.

---

## 10. References

- Anscombe, F. J. (1973). Graphs in statistical analysis. *The American Statistician*, 27(1), 17–21.
- Pearson, K. (1895). Notes on regression and inheritance in the case of two parents. *Proceedings of the Royal Society*, 58, 240–242.
- Spearman, C. (1904). The proof and measurement of association between two things. *American Journal of Psychology*, 15(1), 72–101.
- Simpson, E. H. (1951). The interpretation of interaction in contingency tables. *Journal of the Royal Statistical Society B*, 13(2), 238–241.
- Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. *American Sociological Review*, 15(3), 351–357.
- Quinlan, J. R. (1993). Combining instance-based and model-based learning. *Proceedings of ICML*. Data: UCI Machine Learning Repository, Auto MPG.

---

## 11. Glossary

- **Association:** a statistical dependence between variables; not necessarily causal.
- **Confounder:** a variable that influences both X and Y and can create or mask an association.
- **Ecological fallacy:** inferring an individual-level relationship from group-level data.
- **Leverage:** how far an observation's x-value is from the centre of the predictor distribution.
- **Monotone:** consistently increasing or consistently decreasing; not necessarily linear.
- **Range restriction:** reduced variation in X or Y, which attenuates correlation.
- **Simpson's paradox:** a pooled association that differs in sign from the local associations.
