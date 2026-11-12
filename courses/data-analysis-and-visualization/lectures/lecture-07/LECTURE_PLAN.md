# Lecture 7: What Does a Regression Model Actually Allow Us to Claim? Ordinary Least Squares, Residual Diagnostics, and Physical Transformations

## Story, assignment, and destination

**Question:** When we fit an Ordinary Least Squares (OLS) line through bivariate data, what are we predicting, what are we assuming, and what do its residuals expose about physical non-linearity, heteroscedasticity, and leverage?

**Engineering brief:** An automotive propulsion consultancy delivers an official regression report to an emissions regulator. The report fits a simple linear regression model predicting fuel economy from vehicle curb weight:
$$\widehat{MPG} = 46.3 - 0.0076 \times \text{Weight (lbs)}, \qquad R^2 = 0.692$$
The consultant declares:
> *"The high $R^2$ of nearly 70% proves the model is valid, linear, and well-specified. Every 1,000 lbs added to any vehicle reduces fuel economy by exactly 7.6 MPG, regardless of whether the vehicle is an ultralight commuter car or a heavy commercial truck."*

Students act as the regulatory technical audit panel. Their task is to dismantle this superficial interpretation:
1. **Derive the OLS estimators from first principles** to understand exactly what OLS minimizes (the squared vertical loss, conditional expectation $E[Y|X]$, not symmetric orthogonal distance).
2. **Perform residual forensics:** Show that despite $R^2 \approx 0.69$, the **Residuals vs. Fitted plot reveals severe parabolic curvature**, proving that the Gauss-Markov linearity assumption is fundamentally violated.
3. **Apply the physical energy transformation:** Vehicle physics dictates that power required to overcome rolling resistance and inertia scales linearly with mass ($F = \mu mg + ma$), meaning *energy consumed per unit distance* is linear in mass. By converting $MPG$ into Fuel Consumption Rate (Gallons per 100 Miles, $GPM = \frac{100}{MPG}$), the relationship becomes genuinely linear! Re-fitting $GPM \sim \text{Weight}$ flattens the residuals into a pristine homoscedastic band.
4. **Dissect leverage and influence:** Derive the Hat Matrix $H$, leverage $h_{ii}$, and Cook's Distance $D_i$ to distinguish between high-leverage outliers and influential points.
5. **Compute prediction uncertainty:** Contrast the hyperbolic confidence interval for the mean response with the wide prediction interval for an individual vehicle.

**Destination:** Students move from treating regression as a black-box curve fitting tool to an exact mathematical framework whose truth lives in its **residuals**, not its $R^2$.

**Class format:** Full 180-minute instructional block.

---

## Learning outcomes

By the end of Lecture 7, students can:

1. **Derive the OLS normal equations** for slope $\hat{\beta}_1 = \frac{s_{xy}}{s_x^2} = r \frac{s_y}{s_x}$ and intercept $\hat{\beta}_0 = \bar{y} - \hat{\beta}_1 \bar{x}$ by minimizing the Residual Sum of Squares ($RSS$).
2. **Prove residual orthogonality properties:** $\sum e_i = 0$, $\sum x_i e_i = 0$, and $\sum \hat{y}_i e_i = 0$.
3. **Prove the Sum of Squares Decomposition:** $TSS = ESS + RSS$, and define $R^2 = 1 - \frac{RSS}{TSS} = r^2$.
4. **Derive the variance and standard errors** of $\hat{\beta}_1$, the estimated mean response $\hat{\mu}_{Y|x_0}$, and a new individual prediction $\hat{y}_{\text{new}|x_0}$.
5. **Explain the geometry of the 4 classic residual diagnostic plots:**
   - Residuals vs. Fitted (linearity and homoscedasticity)
   - Normal Q-Q Plot (normality of errors)
   - Scale-Location Plot (variance stability)
   - Residuals vs. Leverage / Cook's Distance (influence)
6. **Derive the Hat Matrix $H = X(X^T X)^{-1} X^T$, leverage $h_{ii}$, and Cook's Distance $D_i = \frac{r_i^2}{2} \left(\frac{h_{ii}}{1 - h_{ii}}\right)$**.
7. **Execute a physics-grounded linearization:** Transform non-linear fuel economy ($MPG$) to fuel consumption ($GPM$), verifying residual repair.
8. **Critique regression misinterpretations:** Extrapolation beyond domain support, conflating prediction with causal manipulation, and $R^2$ obsession.

---

## Timed teaching sequence (180 Minutes)

| Time | Phase | Focus and Activity | Mathematical Work | Student Output |
|---|---|---|---|---|
| **00:00–00:20** (20m) | **Act 1: The Myth of High $R^2$** | The consultant's $MPG \sim \text{Weight}$ claim. Why $R^2=0.69$ hides a catastrophic model failure. | Inspect $R^2$ formula and predict residual pattern when a reciprocal law is fit with a straight line. | Written diagnosis of the consultant's claim. |
| **00:20–01:00** (40m) | **Act 2: Board Derivations — OLS Normal Equations & Residuals** | Derivation of $\hat{\beta}_0, \hat{\beta}_1$; Orthogonality proofs; Sum of Squares decomposition ($TSS = ESS + RSS$). | 1. Calculus minimization of $\sum (y_i - \beta_0 - \beta_1 x_i)^2$.<br>2. Cross-product cancellation in variance decomposition. | Full algebraic derivation in notes. |
| **01:00–01:10** (10m) | **Act 3: Student Pair Calibration** | Hand-compute OLS slope $\hat{\beta}_1$, intercept $\hat{\beta}_0$, and residuals $e_i$ on a 5-point dataset. Verify $\sum e_i = 0$. | Compute $\bar{x}, \bar{y}, s_{xy}, s_x^2, \hat{\beta}_1, \hat{\beta}_0$ by hand. | Hand-computed regression equation and residual vector. |
| **01:10–01:25** (15m) | **Break** | Namaz / Refreshment Break. | — | — |
| **01:25–01:55** (30m) | **Act 4: Board Derivations — Uncertainty, Leverage & Cook's Distance** | Gauss-Markov variance, Standard Error of slope, Confidence vs Prediction intervals, Hat matrix $h_{ii}$, and Cook's $D_i$. | 1. Hyperbolic SE derivation for $x_0$.<br>2. Derivation of $h_{ii} = \frac{1}{n} + \frac{(x_i - \bar{x})^2}{\sum (x_j - \bar{x})^2}$.<br>3. Cook's $D$ decomposition. | Annotated derivations of leverage and prediction bounds. |
| **01:55–02:25** (30m) | **Act 5: Live Coding (Statsmodels & Diagnostic Plots)** | Code walkthrough on Vehicle Dataset: Fit $MPG \sim Weight$, generate the 4 diagnostic plots, apply $GPM = 100/MPG$, re-fit and verify repair. | Inspect residuals vs fitted; calculate Cook's $D$ for heavy vehicles; verify homoscedasticity in $GPM$. | Live script execution and residual diagnostic comparison. |
| **02:25–02:50** (25m) | **Act 6: Evidence Workshop — The Model Autopsy** | Students inspect 3 flawed regression models (curvature, heteroscedasticity, leverage point); propose corrective transformation. | Identify Gauss-Markov violation from diagnostic plots; calculate leverage threshold $2p/n$. | Completed model diagnostic audit sheet. |
| **02:50–03:00** (10m) | **Act 7: Research Clinic Milestone 1 Checkpoint** | Verify project group formation; inspect candidate anchor papers and public datasets for the semester paper pipeline. | Check observational unit and measurement validity of proposed datasets. | Finalized research topic candidates. |

---

## Detailed Board Derivations

### Board Panel 1: Derivation of the OLS Normal Equations
Given bivariate observations $(x_1, y_1), \dots, (x_n, y_n)$, we model $y_i = \beta_0 + \beta_1 x_i + \epsilon_i$.  
We seek $\hat{\beta}_0, \hat{\beta}_1$ minimizing the Residual Sum of Squares:
$$S(\beta_0, \beta_1) = \sum_{i=1}^n e_i^2 = \sum_{i=1}^n (y_i - \beta_0 - \beta_1 x_i)^2$$

1. **Partial derivative with respect to $\beta_0$:**
   $$\frac{\partial S}{\partial \beta_0} = -2\sum_{i=1}^n (y_i - \beta_0 - \beta_1 x_i) = 0$$
   $$\sum_{i=1}^n y_i - n\beta_0 - \beta_1 \sum_{i=1}^n x_i = 0 \implies \bar{y} - \beta_0 - \beta_1 \bar{x} = 0$$
   $$\therefore \hat{\beta}_0 = \bar{y} - \hat{\beta}_1 \bar{x} \quad \text{(Equation 1)}$$
   *Consequence:* The fitted OLS line always passes through the bivariate centroid $(\bar{x}, \bar{y})$.

2. **Partial derivative with respect to $\beta_1$:**
   $$\frac{\partial S}{\partial \beta_1} = -2\sum_{i=1}^n x_i (y_i - \beta_0 - \beta_1 x_i) = 0 \quad \text{(Equation 2)}$$
   Substitute $\hat{\beta}_0 = \bar{y} - \hat{\beta}_1 \bar{x}$ into Equation 2:
   $$\sum_{i=1}^n x_i \big(y_i - (\bar{y} - \hat{\beta}_1 \bar{x}) - \hat{\beta}_1 x_i\big) = 0$$
   $$\sum_{i=1}^n x_i \big((y_i - \bar{y}) - \hat{\beta}_1 (x_i - \bar{x})\big) = 0$$
   Recall that $\sum (x_i - \bar{x}) = 0$, so $\sum \bar{x} (y_i - \bar{y}) = 0$. We can replace $x_i$ with $(x_i - \bar{x})$:
   $$\sum_{i=1}^n (x_i - \bar{x})(y_i - \bar{y}) - \hat{\beta}_1 \sum_{i=1}^n (x_i - \bar{x})^2 = 0$$
   $$\therefore \hat{\beta}_1 = \frac{\sum_{i=1}^n (x_i - \bar{x})(y_i - \bar{y})}{\sum_{i=1}^n (x_i - \bar{x})^2} = \frac{s_{xy}}{s_x^2} = r_{xy} \frac{s_y}{s_x} \quad \blacksquare$$

---

### Board Panel 2: Residual Orthogonality & Variance Decomposition
Define residual $e_i = y_i - \hat{y}_i = y_i - (\hat{\beta}_0 + \hat{\beta}_1 x_i)$.

1. **Sum of residuals is zero:**
   From $\frac{\partial S}{\partial \beta_0} = 0 \implies \sum_{i=1}^n e_i = 0 \implies \bar{e} = 0$.
2. **Residuals are orthogonal to $X$:**
   From $\frac{\partial S}{\partial \beta_1} = 0 \implies \sum_{i=1}^n x_i e_i = 0$.
3. **Residuals are orthogonal to fitted values $\hat{Y}$:**
   $$\sum_{i=1}^n \hat{y}_i e_i = \sum_{i=1}^n (\hat{\beta}_0 + \hat{\beta}_1 x_i) e_i = \hat{\beta}_0 \sum e_i + \hat{\beta}_1 \sum x_i e_i = 0 + 0 = 0$$
4. **Sum of Squares Decomposition ($TSS = ESS + RSS$):**
   $$y_i - \bar{y} = (\hat{y}_i - \bar{y}) + (y_i - \hat{y}_i) = (\hat{y}_i - \bar{y}) + e_i$$
   Squaring both sides and summing:
   $$\sum_{i=1}^n (y_i - \bar{y})^2 = \sum_{i=1}^n (\hat{y}_i - \bar{y})^2 + \sum_{i=1}^n e_i^2 + 2\sum_{i=1}^n (\hat{y}_i - \bar{y}) e_i$$
   The cross-product term is:
   $$\sum (\hat{y}_i - \bar{y}) e_i = \sum \hat{y}_i e_i - \bar{y} \sum e_i = 0 - 0 = 0$$
   $$\therefore \underbrace{\sum_{i=1}^n (y_i - \bar{y})^2}_{TSS} = \underbrace{\sum_{i=1}^n (\hat{y}_i - \bar{y})^2}_{ESS} + \underbrace{\sum_{i=1}^n e_i^2}_{RSS} \quad \blacksquare$$
   Coefficient of Determination:
   $$R^2 = \frac{ESS}{TSS} = 1 - \frac{RSS}{TSS} = \left(r \frac{s_y}{s_x}\right)^2 \frac{\sum (x_i - \bar{x})^2}{\sum (y_i - \bar{y})^2} = r^2$$

---

### Board Panel 3: Confidence Bands vs. Prediction Intervals
Under the Gauss-Markov model with normal errors: $\epsilon_i \overset{iid}{\sim} \mathcal{N}(0, \sigma^2)$.  
Unbiased error variance estimator: $s^2 = \frac{RSS}{n-2}$.

1. **Standard Error of the Slope $\hat{\beta}_1$:**
   $$\hat{\beta}_1 = \sum w_i y_i \quad \text{where } w_i = \frac{x_i - \bar{x}}{\sum (x_j - \bar{x})^2}$$
   $$\operatorname{Var}(\hat{\beta}_1) = \sum w_i^2 \operatorname{Var}(y_i) = \sigma^2 \sum \frac{(x_i - \bar{x})^2}{(\sum (x_j - \bar{x})^2)^2} = \frac{\sigma^2}{\sum (x_i - \bar{x})^2}$$
   $$\operatorname{SE}(\hat{\beta}_1) = \frac{s}{\sqrt{\sum (x_i - \bar{x})^2}} = \frac{s}{s_x \sqrt{n-1}}$$

2. **Confidence Interval for the Mean Response at $x_0$:**
   $$\hat{\mu}_{Y|x_0} = \bar{y} + \hat{\beta}_1 (x_0 - \bar{x})$$
   $$\operatorname{Var}(\hat{\mu}_{Y|x_0}) = \operatorname{Var}(\bar{y}) + (x_0 - \bar{x})^2 \operatorname{Var}(\hat{\beta}_1) = \frac{\sigma^2}{n} + \frac{\sigma^2 (x_0 - \bar{x})^2}{\sum (x_i - \bar{x})^2}$$
   $$\operatorname{SE}(\hat{\mu}_{Y|x_0}) = s \sqrt{\frac{1}{n} + \frac{(x_0 - \bar{x})^2}{\sum (x_i - \bar{x})^2}}$$
   *Geometry:* Hyperbolic band centered at $\bar{x}$, narrowest at $x_0 = \bar{x}$.

3. **Prediction Interval for an Individual New Observation at $x_0$:**
   $$y_{\text{new}} - \hat{y}_0 = \mu_{Y|x_0} + \epsilon_{\text{new}} - \hat{\mu}_{Y|x_0}$$
   $$\operatorname{Var}(y_{\text{new}} - \hat{y}_0) = \sigma^2 + \operatorname{Var}(\hat{\mu}_{Y|x_0}) = \sigma^2 \left(1 + \frac{1}{n} + \frac{(x_0 - \bar{x})^2}{\sum (x_i - \bar{x})^2}\right)$$
   $$\operatorname{SE}(\hat{y}_{\text{pred}}) = s \sqrt{1 + \frac{1}{n} + \frac{(x_0 - \bar{x})^2}{\sum (x_i - \bar{x})^2}}$$
   *Critical distinction:* Even with infinite sample size ($n \to \infty$), the prediction interval has an irreducible uncertainty $\pm t_{\alpha/2} s \cdot 1$.

---

### Board Panel 4: Leverage, Standardized Residuals, and Cook's Distance
In matrix notation, $\hat{\mathbf{y}} = \mathbf{H}\mathbf{y}$, where Hat Matrix $\mathbf{H} = \mathbf{X}(\mathbf{X}^T\mathbf{X})^{-1}\mathbf{X}^T$.

1. **Leverage ($h_{ii}$):**
   In simple bivariate regression, the diagonal element $h_{ii}$ is:
   $$h_{ii} = \frac{1}{n} + \frac{(x_i - \bar{x})^2}{\sum_{j=1}^n (x_j - \bar{x})^2}$$
   *Properties:* $\frac{1}{n} \le h_{ii} \le 1$, and $\sum_{i=1}^n h_{ii} = p = 2$. Average leverage $\bar{h} = \frac{2}{n}$.  
   A point with $h_{ii} > 2\bar{h} = \frac{4}{n}$ has **high leverage** (isolated in predictor space).
2. **Standardized Residual ($r_i$):**
   Since $\operatorname{Var}(e_i) = \sigma^2 (1 - h_{ii})$:
   $$r_i = \frac{e_i}{s \sqrt{1 - h_{ii}}}$$
3. **Cook's Distance ($D_i$):**
   Measures the squared Euclidean shift in all fitted values when observation $i$ is omitted:
   $$D_i = \frac{\sum_{j=1}^n (\hat{y}_j - \hat{y}_{j(-i)})^2}{p \cdot s^2} = \frac{r_i^2}{2} \left(\frac{h_{ii}}{1 - h_{ii}}\right)$$
   *The Factorization:*
   $$\text{Cook's } D = \frac{1}{2} \times \underbrace{r_i^2}_{\text{Outlyingness in } Y} \times \underbrace{\frac{h_{ii}}{1 - h_{ii}}}_{\text{Leverage in } X}$$
   A point changes the regression line only if it has *both* unusual $X$ and large residual $Y$. Threshold: $D_i > \frac{4}{n}$ or $D_i > 1$.

---

## The Physical Transformation Case Study

### The Engineering Reality
In vehicle physics:
- Energy required to travel distance $D$ is $E = F_{\text{tractive}} \times D$.
- Tractive force at steady speed: $F = \mu_{\text{roll}} M g + \frac{1}{2}\rho C_d A v^2$.
- The fuel energy consumed per mile is proportional to mass $M$:
  $$\text{Fuel Consumption Rate} \propto M$$
- Because $MPG = \frac{\text{Distance}}{\text{Fuel Volume}} = \frac{1}{\text{Consumption Rate}}$:
  $$MPG \propto \frac{1}{M}$$
- Fitting $MPG = \beta_0 + \beta_1 M$ forces a straight line onto a hyperbola. The residuals $e_i$ will be positive at low weights, negative at mid weights, and positive at heavy weights—forming an unmistakable U-shaped parabola.
- **The Repair:** Define Fuel Consumption $GPM = \frac{100}{MPG}$.
  Now fit: $GPM = \alpha_0 + \alpha_1 \text{Weight}$.
  This linearizes the physics, restores Gauss-Markov homoscedasticity, and flattens the Residuals vs. Fitted plot.
