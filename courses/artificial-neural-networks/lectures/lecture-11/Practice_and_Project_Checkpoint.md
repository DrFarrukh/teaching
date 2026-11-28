# Lecture 11 Practice & Week 12 Project Checkpoint

## Graduate Practice Exercises

### Practice 1 — Coupled L2 vs. Decoupled AdamW (Analytical)

Consider a 2-parameter model with $w_0 = [1.0, 1.0]^\top$ and anisotropic gradient magnitudes $g_1 = 10.0$, $g_2 = 0.1$:

1. Write the first-step effective update for **Adam + L2** (where weight decay $\lambda w$ is added to the gradient $g_i$ before computing $m_t$ and $v_t$) versus **AdamW** (where $-\eta \lambda w$ is applied directly to $w_t$ outside the adaptive denominator $\sqrt{\hat{v}_t} + \epsilon$).
2. Explain why coupled L2 produces an anisotropic weight ratio (`2.3895` in Experiment 1) while AdamW preserves `1.0000`.
3. Under what scaling of $\lambda$ would coupled L2 match AdamW for a single parameter with constant $v_t$, and why does that break when gradients vary across layers?

### Practice 2 — BatchNorm Scale Invariance & Normalization Alternatives (Math + Code)

1. Prove analytically that for any $\alpha > 0$ and `Conv2d(..., bias=False)` followed by `BatchNorm2d`, $\text{BN}(\alpha W x) = \text{BN}(W x)$ and $\|\nabla_{\alpha W}\mathcal{L}\|_2 = \frac{1}{\alpha}\|\nabla_W\mathcal{L}\|_2$.
2. Modify `SmallBNNet` in `lecture_11_experiments.py` to replace `BatchNorm2d(12)` with `GroupNorm(4, 12)` and `LayerNorm([12, 8, 8])`. Measure single-sample output drift at `batch_size = 1` in both `train()` and `eval()` modes and compare against `BatchNorm2d` (`0.051759` in `train()`, `6.83e-08` in `eval()`).

### Practice 3 — Deeper Residual Networks & Pre-Activation Ablation (Code)

Extend `Deep16CNN` in `lecture_11_experiments.py` to `Deep32CNN` (`num_blocks = 16`, `33` conv layers total) on `make_pattern_dataset`:

1. Compare **Post-Activation** (`Conv -> BN -> ReLU -> Conv -> BN + Skip -> ReLU`) against **Pre-Activation** (`BN -> ReLU -> Conv -> BN -> ReLU -> Conv + Skip`).
2. Report trainable parameter counts, initialization `block_1 / block_16` gradient norm ratios, best validation accuracy, and held-out test accuracy under the same `30`-epoch `AdamW` + `CosineAnnealingLR` protocol.

### Practice 4 — Dilated 1D Receptive Fields & Pooling Sensitivity (Code)

Using `make_sensor_dataset` with strict subject-grouped splits (`16 / 4 / 4` subjects):

1. Increase `lag_steps` from `16` to `24`. Compute the minimum dilation schedule `(d1, d2, d3)` with `kernel_size = 5` needed for $\text{RF} > 24$, and verify the test accuracy of `Standard 1D CNN` vs. your new `Dilated 1D CNN`.
2. Replace `AdaptiveMaxPool1d(1)` with `AdaptiveAvgPool1d(1)` in `SensorConv1D((1, 2, 4))` and report how averaging over `L = 128` steps affects detection of the brief (`sigma = 0.8`) spike.

---

## Week 12 Project Checkpoint Checklist

Submit the following four items in your course project repository before Week 12:

1. **Dataset specification & data dictionary**
   - Document tensor shapes, dtypes, target definitions, class/value distributions, and all per-sample or per-window preprocessing invariants (e.g., per-window DC removal).
2. **Subject- or time-safe split**
   - Define your grouping key (subject ID, recording session, or chronological cutoff) and include an automated disjointness assertion verifying zero overlap across `train`, `val`, and `test`.
3. **Simple / non-neural or unstructured baseline**
   - Train and evaluate a baseline (e.g., linear model, logistic regression, or flattened MLP) on the exact same split, reporting parameter count, validation metric, and held-out test metric.
4. **First neural model & training bridge**
   - Provide a reproducible training script with fixed seed, complete tensor shape trace for one batch, `AdamW` + LR schedule, `model.eval()` validation/test evaluation, `state_dict()` checkpointing, and an explicit **evidence boundary** separating measured results from unverified claims.
