# Board Plan: AI-854 Lecture 7 (Linear Regression & Residual Diagnostics)

**Theme:** What does a regression model actually allow us to claim? Ordinary Least Squares, Residual Diagnostics, and Physical Transformations.  
**Total teaching time:** 180 minutes.  
**Board organization:** Four chalkboard/whiteboard panels maintained chronologically across the three hours.

---

## Panel 1: Calculus Derivation of OLS Normal Equations (Minutes 20–40)

```text
+-----------------------------------------------------------------------------------------+
| PANEL 1: ORDINARY LEAST SQUARES CRITERION & NORMAL EQUATIONS                            |
|                                                                                         |
| Data: (x_1, y_1), ..., (x_n, y_n)      Model: y_i = β_0 + β_1 x_i + ε_i                 |
|                                                                                         |
| Objective: Minimize Residual Sum of Squares (RSS):                                      |
|   S(β_0, β_1) = ∑_{i=1}^n e_i² = ∑_{i=1}^n (y_i - β_0 - β_1 x_i)²                       |
|                                                                                         |
| First-Order Condition 1: ∂S / ∂β_0 = 0                                                  |
|   -2 ∑_{i=1}^n (y_i - β_0 - β_1 x_i) = 0                                                |
|   ∑ y_i - n β_0 - β_1 ∑ x_i = 0   =>   ȳ - β_0 - β_1 x̄ = 0                              |
|   => β̂_0 = ȳ - β̂_1 x̄   (Equation 1)                                                     |
|   [Geometric truth: The regression line ALWAYS passes through centroid (x̄, ȳ)]          |
|                                                                                         |
| First-Order Condition 2: ∂S / ∂β_1 = 0                                                  |
|   -2 ∑_{i=1}^n x_i (y_i - β_0 - β_1 x_i) = 0   (Equation 2)                             |
|                                                                                         |
| Substitute β̂_0 = ȳ - β̂_1 x̄ into Equation 2:                                             |
|   ∑ x_i [ (y_i - ȳ) - β̂_1 (x_i - x̄) ] = 0                                              |
|                                                                                         |
| Note: ∑ x̄ (y_i - ȳ) = 0, so replace x_i with (x_i - x̄):                                 |
|   ∑ (x_i - x̄)(y_i - ȳ) - β̂_1 ∑ (x_i - x̄)² = 0                                           |
|                                                                                         |
|   => β̂_1 = [ ∑ (x_i - x̄)(y_i - ȳ) ] / [ ∑ (x_i - x̄)² ]                                  |
|          = s_xy / s_x² = r_xy * (s_y / s_x)    ■                                        |
+-----------------------------------------------------------------------------------------+
```

---

## Panel 2: Orthogonality & Variance Decomposition (Minutes 40–60)

```text
+-----------------------------------------------------------------------------------------+
| PANEL 2: PROPERTIES OF RESIDUALS & SUM OF SQUARES                                       |
|                                                                                         |
| Residual Definition: e_i = y_i - ŷ_i = y_i - (β̂_0 + β̂_1 x_i)                             |
|                                                                                         |
| THREE ORTHOGONALITY THEOREMS:                                                           |
|   1. Zero Mean:          ∑ e_i = 0  =>  ē = 0                                           |
|   2. Orthogonal to X:    ∑ x_i e_i = 0  =>  Cov(x, e) = 0                               |
|   3. Orthogonal to Ŷ:    ∑ ŷ_i e_i = ∑ (β̂_0 + β̂_1 x_i) e_i = 0                          |
|                                                                                         |
| VARIANCE DECOMPOSITION (TSS = ESS + RSS):                                               |
|   (y_i - ȳ) = (ŷ_i - ȳ) + (y_i - ŷ_i) = (ŷ_i - ȳ) + e_i                                  |
|                                                                                         |
|   Square and sum both sides:                                                            |
|     ∑ (y_i - ȳ)² = ∑ (ŷ_i - ȳ)² + ∑ e_i² + 2 ∑ (ŷ_i - ȳ) e_i                            |
|                                                                                         |
|   Cross-product term:                                                                   |
|     ∑ (ŷ_i - ȳ) e_i = ∑ ŷ_i e_i - ȳ ∑ e_i = 0 - 0 = 0                                   |
|                                                                                         |
|   => ∑ (y_i - ȳ)²  =  ∑ (ŷ_i - ȳ)²  +  ∑ e_i²                                           |
|        TSS         =      ESS        +     RSS      ■                                   |
|   (Total Variation) = (Explained)    + (Residual)                                       |
|                                                                                         |
| Coefficient of Determination:                                                           |
|   R² = ESS / TSS = 1 - (RSS / TSS) = r_xy²  (in simple linear regression)               |
+-----------------------------------------------------------------------------------------+
```

---

## Panel 3: Uncertainty, Confidence Bands & Prediction Intervals (Minutes 85–115)

```text
+-----------------------------------------------------------------------------------------+
| PANEL 3: GAUSS-MARKOV UNCERTAINTY & THE HYPERBOLIC FLARE                                |
|                                                                                         |
| Assumptions: ε_i ~ i.i.d. N(0, σ²). Unbiased error variance: s² = RSS / (n - 2)         |
|                                                                                         |
| Standard Error of Slope:                                                                |
|   SE(β̂_1) = s / √[ ∑(x_i - x̄)² ] = s / [ s_x √(n - 1) ]                                 |
|                                                                                         |
| AT A SPECIFIC POINT x_0:                                                                |
|                                                                                         |
| 1. Mean Response ŷ_0 = E[Y | X = x_0]:                                                  |
|    SE(μ̂_{Y|x_0}) = s * √[ 1/n + (x_0 - x̄)² / ∑(x_i - x̄)² ]                              |
|    => Hyperbolic band: NARROWEST at centroid x̄, flaring out as (x_0 - x̄)² grows        |
|                                                                                         |
| 2. Individual New Observation y_new = β_0 + β_1 x_0 + ε_new:                            |
|    SE(ŷ_pred) = s * √[ 1 + 1/n + (x_0 - x̄)² / ∑(x_i - x̄)² ]                             |
|                                                                                         |
| Visual Geometry:                                                                        |
|    y ^                                    /  Prediction Interval (Irreducible ± t*s)    |
|      |                                   / /                                            |
|      |               -------------------/ / Confidence Band (Shrinks as n -> ∞)         |
|      |              /  ==================/                                              |
|      |             /  /   OLS LINE      /                                               |
|      |            /  /                 /                                                |
|      |           /====================/                                                 |
|      |          / /                                                                     |
|      |         / /                                                                      |
|      +-----------------------+---------------------------> x                            |
|                             x̄                                                           |
+-----------------------------------------------------------------------------------------+
```

---

## Panel 4: Leverage ($h_{ii}$) & Cook's Distance ($D_i$) (Minutes 115–135)

```text
+-----------------------------------------------------------------------------------------+
| PANEL 4: LEVERAGE, STANDARDIZED RESIDUALS & COOK'S DISTANCE                             |
|                                                                                         |
| Hat Matrix: ŷ = H y  where  H = X(XᵀX)⁻¹Xᵀ                                              |
|                                                                                         |
| Diagonal Element = Leverage h_ii:                                                       |
|   h_ii = 1/n + (x_i - x̄)² / ∑_{j=1}^n (x_j - x̄)²                                        |
|   Properties:  1/n ≤ h_ii ≤ 1,   ∑ h_ii = p = 2,   average leverage h̄ = 2/n             |
|   High leverage threshold: h_ii > 2 * (2/n) = 4/n                                       |
|                                                                                         |
| Standardized Residual:                                                                  |
|   Var(e_i) = σ² (1 - h_ii)  =>  r_i = e_i / [ s √(1 - h_ii) ]                           |
|                                                                                         |
| COOK'S DISTANCE (Measure of Total Influence):                                           |
|   D_i = ∑_{j=1}^n (ŷ_j - ŷ_{j(-i)})² / (2 s²)                                           |
|                                                                                         |
| THE MASTER FACTORIZATION:                                                               |
|   D_i = (1/2) * [ r_i² ] * [ h_ii / (1 - h_ii) ]                                        |
|         \___/   \______/   \___________________/                                        |
|         Scale   Residual        Leverage                                                |
|                 Outlyingness    Extremity                                               |
|                                                                                         |
| A point alters the model ONLY if it is unusual in Y AND extreme in X!                  |
+-----------------------------------------------------------------------------------------+
```
