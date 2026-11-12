# Student Study Guide: Lecture 7 (Linear Regression & Residual Diagnostics)

**Course:** AI-854 Data Analysis and Visualization  
**Session:** Lecture 7: What Does a Regression Model Actually Allow Us to Claim?  
**Instructor:** Dr. Farrukh Qureshi  

---

## 1. Core Mathematical Reference Card

### 1.1 Ordinary Least Squares (OLS) Estimators
For bivariate data $(x_1, y_1), \dots, (x_n, y_n)$ and model $y_i = \beta_0 + \beta_1 x_i + \epsilon_i$:
$$\hat{\beta}_1 = \frac{\sum_{i=1}^n (x_i - \bar{x})(y_i - \bar{y})}{\sum_{i=1}^n (x_i - \bar{x})^2} = \frac{s_{xy}}{s_x^2} = r_{xy} \frac{s_y}{s_x}, \qquad \hat{\beta}_0 = \bar{y} - \hat{\beta}_1 \bar{x}$$
* **Centroid Rule:** The OLS regression line always passes through the sample center of gravity $(\bar{x}, \bar{y})$.

### 1.2 The Three Fundamental Residual Theorems
Define residual $e_i = y_i - \hat{y}_i$:
1. **Zero Mean:** $\sum_{i=1}^n e_i = 0 \implies \bar{e} = 0$.
2. **Orthogonality to Predictor:** $\sum_{i=1}^n x_i e_i = 0 \implies \operatorname{Cov}(X, e) = 0$.
3. **Orthogonality to Fitted Values:** $\sum_{i=1}^n \hat{y}_i e_i = 0 \implies \operatorname{Cov}(\hat{Y}, e) = 0$.

### 1.3 Variance Decomposition & $R^2$
$$TSS = ESS + RSS \iff \sum_{i=1}^n (y_i - \bar{y})^2 = \sum_{i=1}^n (\hat{y}_i - \bar{y})^2 + \sum_{i=1}^n e_i^2$$
$$R^2 = \frac{ESS}{TSS} = 1 - \frac{RSS}{TSS} = r_{xy}^2$$
* **Critical Rule:** $R^2$ measures explained variance around the line; it **cannot** detect non-linear curvature or model misspecification.

### 1.4 Inference: Confidence Band vs. Prediction Interval
Error variance estimator: $s^2 = \frac{RSS}{n-2}$.
1. **Confidence Interval for Mean Response $E[Y \mid X = x_0]$:**
   $$\operatorname{SE}(\hat{\mu}_{Y|x_0}) = s \sqrt{\frac{1}{n} + \frac{(x_0 - \bar{x})^2}{\sum (x_i - \bar{x})^2}}$$
   *Shrinks to zero as $n \to \infty$. Narrowest at $x_0 = \bar{x}$.*
2. **Prediction Interval for an Individual New Observation $y_{\text{new} \mid x_0}$:**
   $$\operatorname{SE}(\hat{y}_{\text{pred}}) = s \sqrt{1 + \frac{1}{n} + \frac{(x_0 - \bar{x})^2}{\sum (x_i - \bar{x})^2}}$$
   *Never shrinks to zero. Bound by irreducible observation noise $\pm t s$.*

### 1.5 Leverage ($h_{ii}$) and Cook's Distance ($D_i$)
* **Leverage:** $h_{ii} = \frac{1}{n} + \frac{(x_i - \bar{x})^2}{\sum (x_j - \bar{x})^2}$. Average $\bar{h} = 2/n$. High leverage: $h_{ii} > 4/n$.
* **Standardized Residual:** $r_i = \frac{e_i}{s \sqrt{1 - h_{ii}}}$.
* **Cook's Distance:**
  $$D_i = \frac{1}{2} \cdot r_i^2 \cdot \left(\frac{h_{ii}}{1 - h_{ii}}\right) = \frac{1}{2} \times (\text{Outlyingness in } Y) \times (\text{Leverage in } X)$$
  *Heuristic influence threshold:* $D_i > 4/n$ or $D_i > 1$.

---

## 2. The 4 Essential Diagnostic Plots

| Diagnostic Plot | What is on the X / Y Axes? | What to Look For | Gauss-Markov Violation |
|---|---|---|---|
| **1. Residuals vs. Fitted** | $X = \hat{y}_i, \quad Y = e_i$ | Should be a flat, horizontal random scatter centered at 0. Parabolic or curved trend indicates non-linearity. | Linearity ($E[\epsilon \mid X] = 0$) |
| **2. Normal Q-Q Plot** | $X = \text{Theoretical Quantiles}, \quad Y = \text{Standardized Residuals}$ | Points should fall strictly on the 45-degree diagonal line. S-shaped curves indicate heavy tails or skewness. | Normality of Errors ($\epsilon \sim \mathcal{N}$) |
| **3. Scale-Location** | $X = \hat{y}_i, \quad Y = \sqrt{\|r_i\|}$ | Should show a flat horizontal band with uniform spread. Funnel or megaphone shapes indicate variance expanding with magnitude. | Homoscedasticity ($\operatorname{Var}(\epsilon \mid X) = \sigma^2$) |
| **4. Residuals vs. Leverage** | $X = h_{ii}, \quad Y = r_i$ | Points beyond $h_{ii} = 4/n$ or outside Cook's Distance contours ($D > 0.5, 1$) single-handedly dictate the regression line. | Influential Outliers |

---

## 3. Python Code Reference (Statsmodels)

```python
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

# Load vehicles dataset
df = pd.read_csv("data/vehicles_efficiency.csv")

# 1. Fit Physical Model: Fuel Consumption (GPM) ~ Weight
model = smf.ols("gpm_100m ~ weight_kg", data=df).fit()
print(model.summary())

# 2. Extract Residuals and Influence Diagnostics
df['residuals'] = model.resid
df['fitted'] = model.fittedvalues

infl = model.get_influence()
df['std_resid'] = infl.resid_studentized_internal
df['leverage'] = infl.hat_matrix_diag
df['cooks_d'] = infl.cooks_distance[0]

# 3. Compute 95% Confidence & Prediction Intervals at x0 = 1500 kg
x0_df = pd.DataFrame({'weight_kg': [1500.0]})
prediction_results = model.get_prediction(x0_df).summary_frame(alpha=0.05)
print(prediction_results[['mean', 'mean_ci_lower', 'mean_ci_upper', 'obs_ci_lower', 'obs_ci_upper']])
```
