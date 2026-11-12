# Evidence Pack: Lecture 7 Model Autopsy Workshop

**Course:** AI-854 Data Analysis and Visualization  
**Session:** Lecture 7 Workshop (Act 6)  
**Deliverable:** Model Autopsy Diagnostic Report  
**Instructions:** Work in groups of 2 or 3. Analyze the diagnostic exhibits below using pen, paper, and calculators. You will defend your conclusions in Act 7.

---

## Exhibit 1: The Regulator's Regression Report

An automotive consultancy submitted an OLS model predicting Fuel Economy ($Y$, in MPG) from Vehicle Curb Weight ($X$, in kg) across $N = 392$ production vehicles:

$$\widehat{MPG} = 46.26 - 0.0168 \times \text{Weight (kg)}$$

### Table 1.1: Model 1 OLS Summary
| Parameter | Coefficient | Standard Error | $t$-statistic | $p$-value | 95% Confidence Interval |
|---|---|---|---|---|---|
| Intercept ($\hat{\beta}_0$) | 46.262 | 0.799 | 57.92 | $< 10^{-15}$ | [44.69, 47.83] |
| Weight ($\hat{\beta}_1$) | -0.01676 | 0.00056 | -29.72 | $< 10^{-15}$ | [-0.0179, -0.0157] |

* $R^2 = 0.692$ (Adjusted $R^2 = 0.691$)
* Residual Standard Error ($s$) = 4.34 MPG
* Sample Size ($n$) = 392

The consultant concludes:
> *"The linear model is exceptionally robust: $t = -29.72$ ($p < 10^{-15}$), and weight alone explains nearly 70% of all variance in fuel economy. Therefore, the relationship is strictly linear, and reducing vehicle weight by 100 kg will save approximately 1.68 MPG consistently across all vehicle categories."*

### Question 1.1 [3 Marks]
1. Based strictly on Table 1.1, why might a non-technical decision maker believe the consultant's claim?
2. What fundamental Gauss-Markov assumption cannot be verified from $t$-statistics, $p$-values, and $R^2$ alone?

---

## Exhibit 2: The Diagnostic Four-Panel Autopsy

The technical audit panel ran the 4 classic residual diagnostic plots on Model 1:

* **Panel A (Residuals vs. Fitted):**
  - For $\hat{y} < 20$ MPG: Residuals are positive ($e_i \in [+2, +12]$).
  - For $20 \le \hat{y} \le 30$ MPG: Residuals are predominantly negative ($e_i \in [-8, -1]$).
  - For $\hat{y} > 30$ MPG: Residuals are positive ($e_i \in [+1, +15]$).
  - The LOWESS smoother traces a distinct, symmetrical U-shaped parabola.
* **Panel B (Normal Q-Q Plot):**
  - Central quantiles fall along the 45-degree line.
  - The upper tail curves sharply upward above the line for theoretical quantiles $> +1.5$.
* **Panel C (Scale-Location):**
  - $\sqrt{|\text{standardized residuals}|}$ increases as fitted values grow beyond 28 MPG.
* **Panel D (Residuals vs. Leverage):**
  - Average leverage $\bar{h} = 2/n = 0.0051$.
  - Three heavy station wagons / luxury sedans exhibit leverage $h_{ii} > 0.020$ (exceeding the high leverage threshold $4/n = 0.0102$).

### Question 2.1 [4 Marks]
1. Diagnose the exact failure mode exposed in Panel A. Which Gauss-Markov assumption is violated?
2. Why does a linear model fit to a reciprocal relationship ($Y \propto 1/X$) produce a U-shaped residual plot? (Hint: compare the chord of a secant line to a convex curve).

---

## Exhibit 3: The Physics-Grounded Linearization

The engineering audit panel proposes replacing Fuel Economy ($MPG$) with Fuel Consumption ($GPM = 100 / MPG$, gallons per 100 miles) based on tractive work equations ($E = F \cdot d \propto m \cdot d$):

$$\widehat{GPM} = 0.623 + 0.00310 \times \text{Weight (kg)}$$

### Table 3.1: Model 2 ($GPM$) Summary
| Metric | Model 1 ($MPG$) | Model 2 ($GPM = 100/MPG$) | Relative Change |
|---|---|---|---|
| $R^2$ | 0.692 | **0.783** | +13.1% explained variance |
| Residual Standard Error ($s$) | 4.34 MPG | 0.771 GPM | Scale-independent repair |
| Residual vs. Fitted Shape | Parabolic U-Shape | **Flat Horizontal Band** | Linearity restored |
| Max Cook's Distance ($D_{\max}$) | 0.054 | 0.046 | Influence stabilized |

### Question 3.1 [4 Marks]
1. Explain physically why Fuel Consumption ($GPM$) is linear in vehicle mass while Fuel Economy ($MPG$) is non-linear.
2. What happened to the Residuals vs. Fitted plot when the physical transformation was applied, and why is Model 2 superior for vehicle engineering decisions?

---

## Exhibit 4: The Extrapolation Hazard & Prediction Bounds

A policymaker asks:
> *"What fuel economy will an experimental ultra-light composite city car weighing 300 kg achieve? What about a 3,500 kg armored transport vehicle?"*

The observed sample weights in the dataset range from $732\text{ kg}$ to $2,336\text{ kg}$ (mean $\bar{x} = 1349.8\text{ kg}$).

### Question 4.1 [4 Marks]
1. Calculate the leverage $h_{00}$ for $x_0 = 3,500\text{ kg}$ using:
   $$h_{00} = \frac{1}{n} + \frac{(x_0 - \bar{x})^2}{\sum (x_i - \bar{x})^2}, \quad \text{where } n = 392, \quad \bar{x} = 1349.8, \quad \sum (x_i - \bar{x})^2 = 53,241,180\text{ kg}^2$$
2. Explain mathematically why predicting at $x_0 = 3,500\text{ kg}$ is hazardous. Why does the prediction interval flare out, and what physical phenomena could invalidate the regression line outside the observed support?
