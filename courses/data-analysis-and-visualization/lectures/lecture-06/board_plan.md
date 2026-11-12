# Board Plan: AI-854 Lecture 6 (Association Foundations)

**Theme:** Do two variables move together, and what hidden structure can reverse that claim?  
**Total teaching time:** 180 minutes.  
**Board organization:** Four panels maintained across the three hours. Do not erase Panel 1 until Panel 4 is complete.

---

## Panel 1: Deviation Products & Sample Covariance (Minutes 20–35)

```text
+-----------------------------------------------------------------------------------------+
| PANEL 1: JOINT DEVIATIONS & SAMPLE COVARIANCE (s_xy)                                    |
|                                                                                         |
| Centroid: (x̄, ȳ),  x̄ = (1/n)Σx_i,  ȳ = (1/n)Σy_i                                      |
|                                                                                         |
|        y                                                                                |
|        ^             Quadrant II             |          Quadrant I                      |
|        |     (x_i - x̄) < 0, (y_i - ȳ) > 0    |  (x_i - x̄) > 0, (y_i - ȳ) > 0            |
|        |           Product: (-)              |        Product: (+)                      |
|      ȳ + - - - - - - - - - - - - - - - - - - * - - - - - - - - - - - - - -              |
|        |                                     |  Centroid (x̄, ȳ)                         |
|        |             Quadrant III            |          Quadrant IV                     |
|        |     (x_i - x̄) < 0, (y_i - ȳ) < 0    |  (x_i - x̄) > 0, (y_i - ȳ) < 0            |
|        |           Product: (+)              |        Product: (-)                      |
|        +-------------------------------------+----------------------------> x          |
|                                              x̄                                          |
|                                                                                         |
| Definition:                                                                             |
|   s_xy = [1 / (n - 1)] Σ (x_i - x̄)(y_i - ȳ)                                             |
|                                                                                         |
| Computational identity:                                                                 |
|   Σ(x_i - x̄)(y_i - ȳ) = Σx_i y_i - n x̄ ȳ                                                |
|   => s_xy = [Σx_i y_i - n x̄ ȳ] / (n - 1)                                                 |
|                                                                                         |
| Units: unit(X) × unit(Y), e.g. kg·GPM.                                                  |
|   Direction is meaningful; scale-free strength is not.                                  |
+-----------------------------------------------------------------------------------------+
```

**Board moves:**

1. Draw the centroid axes; label the four quadrants.
2. Ask why quadrants I and III contribute positive products.
3. Derive the computational identity in one line.
4. Explain n − 1: two means are estimated, so one degree of freedom is lost.

**Teaching caution:** covariance is not “the strength.” It carries units and depends on scale.

---

## Panel 2: Pearson's r & the Cauchy–Schwarz Bound (Minutes 35–55)

```text
+-----------------------------------------------------------------------------------------+
| PANEL 2: STANDARDIZED CORRELATION & THE BOUND PROOF                                     |
|                                                                                         |
| Normalization:                                                                          |
|   r = s_xy / (s_x s_y)                                                                  |
|     = Σ(x_i - x̄)(y_i - ȳ) / √[Σ(x_i - x̄)² · Σ(y_i - ȳ)²]                              |
|                                                                                         |
| Vector form:  u = x - x̄1,  v = y - ȳ1                                                   |
|   r = (u · v) / (||u||₂ ||v||₂) = cos θ                                                 |
|                                                                                         |
| THE BOUND PROOF (discriminant method):                                                  |
|   Let g(λ) = Σ (u_i - λ v_i)² for any real λ.                                           |
|   Since g is a sum of squares, g(λ) ≥ 0 for all λ.                                      |
|                                                                                         |
|   Expand:                                                                               |
|     g(λ) = A λ² + B λ + C                                                               |
|     A = Σv_i² > 0,  B = -2Σu_i v_i,  C = Σu_i² > 0                                      |
|                                                                                         |
|   A non-negative quadratic has Δ = B² - 4AC ≤ 0:                                        |
|     (-2Σu_i v_i)² - 4(Σv_i²)(Σu_i²) ≤ 0                                                 |
|     4(Σu_i v_i)² ≤ 4(Σu_i²)(Σv_i²)                                                      |
|     r² ≤ 1   <=>   -1 ≤ r ≤ +1    ■                                                     |
|                                                                                         |
| AFFINE INVARIANCE:                                                                      |
|   If X' = aX + b,  Y' = cY + d  (a, c ≠ 0):                                             |
|   r(X', Y') = [ac / (|a||c|)] r(X, Y) = sign(ac) · r(X, Y)                              |
+-----------------------------------------------------------------------------------------+
```

**Board moves:**

1. Start with the geometric cosine; it gives students an image before the algebra.
2. Write the quadratic \(g(\lambda)\); pause at the discriminant condition.
3. State the equality case: all points exactly on a line.
4. Prove affine invariance; emphasise the sign flip when an axis is reversed.

**Teaching caution:** \(r\) is not the slope. A steep line can have a modest \(r\) if the points are noisy.

---

## Panel 3: Spearman's Rank Correlation (Minutes 80–92)

```text
+-----------------------------------------------------------------------------------------+
| PANEL 3: LINEARITY VS MONOTONICITY & RANK CORRELATION                                   |
|                                                                                         |
| Pearson's blind spots:                                                                  |
|   1. Parabola Y = X² on [-3, 3] => Σx_i y_i = 0 => r = 0 (dependent, not linear)         |
|   2. Reciprocal physics: MPG ∝ 1/Mass => secants diverge from the chord                 |
|   3. Leverage: one extreme point can move r from 0.99 to -0.07                          |
|                                                                                         |
| Rank transform:                                                                         |
|   R_i = rank(x_i),  S_i = rank(y_i) ∈ {1, ..., n}                                       |
|                                                                                         |
| Known sums for {1, ..., n}:                                                             |
|   R̄ = S̄ = (n + 1)/2                                                                    |
|   ΣR_i² = n(n + 1)(2n + 1)/6                                                            |
|   Σ(R_i - R̄)² = n(n² - 1)/12                                                            |
|                                                                                         |
| Let d_i = R_i - S_i:                                                                    |
|   Σd_i² = 2ΣR_i² - 2ΣR_i S_i                                                            |
|   => ΣR_i S_i = ΣR_i² - (1/2)Σd_i²                                                      |
|                                                                                         |
| Substitute into Pearson on ranks:                                                       |
|   Numerator = n(n² - 1)/12 - (1/2)Σd_i²                                                 |
|   Denominator = n(n² - 1)/12                                                            |
|   => ρ_s = 1 - [6Σd_i²] / [n(n² - 1)]    ■                                              |
+-----------------------------------------------------------------------------------------+
```

**Board moves:**

1. Derive the formula for untied ranks.
2. State the midrank rule for ties; do not use the shortcut formula blindly.
3. Use the Anscombe numbers: II \(\rho=0.691\), III \(\rho=0.991\), IV \(\rho=0.500\).
4. Conclude: \(\rho\) detects monotone order; it does not repair a non-monotone curve or a leverage stack.

---

## Panel 4: Confounding & Simpson's Reversal (Minutes 92–105)

```text
+-----------------------------------------------------------------------------------------+
| PANEL 4: THE LAW OF TOTAL COVARIANCE & THE COMPOSITION EFFECT                           |
|                                                                                         |
| Partition by Z (e.g. engine class):                                                     |
|                                                                                         |
|   Cov(X, Y) = E[ Cov(X, Y | Z) ]  +  Cov( E[X | Z], E[Y | Z] )                          |
|               \_________________/     \______________________/                          |
|               within-group             between-group centroid                           |
|                                                                                         |
| FLEET NUMBERS (all 392 vehicles):                                                       |
|   within  = +54.5 kg·s   (positive; all four local covariances are non-negative)         |
|   between = -497.5 kg·s  (negative; group means move down and to the right)             |
|   total   = -443.1 kg·s  (the number a naive analyst reports)                           |
|                                                                                         |
|   between / within = 9.1×, opposite signs                                               |
|                                                                                         |
| WHY THE POOLED SIGN FLIPS:                                                              |
|   Heavier classes carry larger, more powerful engines. The class means therefore move    |
|   strongly downward in acceleration time as weight rises. That between-class term        |
|   overwhelms the small positive within-class covariances.                                |
|                                                                                         |
| HONEST WITHIN-CLASS READ:                                                               |
|   4-cyl: r = +0.024 (essentially zero)                                                  |
|   6-cyl: r = +0.607 (clear positive)                                                    |
|   8-cyl: r = +0.017 (essentially zero)                                                  |
|   other: r = +0.851 (n = 7; unstable, do not over-read)                                 |
+-----------------------------------------------------------------------------------------+
```

**Board moves:**

1. Prove the identity with iterated expectations.
2. Put the numerical decomposition on the board: \(+54.5\), \(-497.5\), \(-443.1\).
3. Draw three clouds whose local slopes are non-negative but whose centroids descend.
4. Ask: “Which term would change if we randomly assigned weight within a class?” This exposes the causal question the memo cannot answer.

**Teaching caution:** do not claim a strong positive within-class effect in every class. The 4- and 8-cylinder associations are essentially zero. The pooled negative sign is a composition effect, not a universal local law.

---

## Board summary (leave visible for Phase 7)

```text
ASSOCIATION AUDIT — FOUR QUESTIONS
1. What is the unit of observation?
2. What does the scatter look like?
3. Does the association survive stratification?
4. What is the effect size, and what would a causal claim require?
```
