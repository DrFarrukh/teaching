# Lecture 11 Student Guide — Modern CNNs & Practical Training Bridge

## Pre-class preparation

- Review Lecture 10 tensor contracts (`[N, C, H, W]`), `Conv2d` output shape and parameter formulas, and the distinction between translation equivariance and invariance.
- Verify your Python environment has the packages in `requirements.txt` (`torch`, `numpy`, `matplotlib`, `jupyter`).
- Skim `ANN_Lec_11_live.ipynb` and `data_dictionary.md` so you know the shapes of the `16×16` geometric pattern dataset and the `(N, 3, 128)` sensor dataset before class.

## Learning targets

- Explain why Adam + L2 differs from decoupled AdamW when gradient magnitudes vary across parameters.
- Separate trainable `nn.Parameter` tensors from non-trainable `register_buffer` state (such as `BatchNorm2d.running_mean` and `running_var`) in `state_dict()` checkpoints.
- Contrast `BatchNorm2d` normalization over `(N, H, W)` per channel against `LayerNorm` over `(C, H, W)` per sample.
- Derive and verify BatchNorm weight-scale invariance: $\text{BN}(\alpha W x) = \text{BN}(W x)$ and $\|\nabla_{\alpha W}\mathcal{L}\|_2 = \frac{1}{\alpha}\|\nabla_W\mathcal{L}\|_2$.
- Explain why deep plain networks degrade and how residual identity skips ($y = x + \mathcal{F}(x)$) preserve gradient flow to early blocks.
- Compute 1D dilated receptive fields and design subject-grouped splits with per-window preprocessing to prevent data leakage.

## Essential formulas & tensor contracts

1D / 2D BatchNorm (training mode, per channel $c$):

```text
mu_c    = mean(x[:, c, ...])          # over (N, H, W) or (N, L)
var_c   = var(x[:, c, ...], unbiased=False)
x_hat   = (x - mu_c) / sqrt(var_c + eps)
y       = gamma_c * x_hat + beta_c
```

Weight-scale invariance under $W \mapsto \alpha W$ ($\alpha > 0$, no bias before BN):

```text
BN(alpha * W x) = BN(W x)
||grad_{alpha W} L||_2 = (1 / alpha) * ||grad_W L||_2
```

Residual block forward & gradient identity path:

```text
y = x + F(x)
dL/dx = dL/dy * (I + dF/dx)
```

1D convolution tensor contract and dilated receptive field (with stride $1$):

```text
input   [N, C_in, L]
weight  [C_out, C_in / groups, k]
output  [N, C_out, L_out]
RF      = 1 + sum_l (k_l - 1) * d_l
```

For `SensorConv1D` ($k = 5$ across 3 layers):
- Standard (`d = (1, 1, 1)`): $1 + 4(1 + 1 + 1) = 13$
- Dilated (`d = (1, 2, 4)`): $1 + 4(1 + 2 + 4) = 29$

## In-class checkpoints

1. **Checkpoint 1 — Optimizer decoupling**: Predict why coupled `Adam + L2` produces an anisotropic weight ratio (`2.3895`) under `grad_scales = [10.0, 0.1]` while `AdamW` preserves `1.0000`.
2. **Checkpoint 2 — BatchNorm `train()` vs. `eval()`**: Predict what happens to single-sample output drift when `model.eval()` is omitted (`0.0518` at `bs=1` and `0.2468` across varied `bs=16` batches vs. `6.83e-08` in `eval()`).
3. **Checkpoint 3 — Plain-16 vs. ResNet-16**: Compare `block_1 / block_8` initialization gradient norm ratios (`5.08e-06` for `Plain-16` vs. `2.187` for `ResNet-16`) and explain why `Plain-16` stalls at `25.0%` (random 4-class chance) while `ResNet-16` reaches `96.0%` test accuracy.
4. **Checkpoint 4 — Temporal receptive field**: Explain why `Standard 1D CNN (RF=13)` achieves `65.83%` test accuracy on $\pm 16$-step lags while `Dilated 1D CNN (RF=29)` achieves `100.00%` with the exact same `5,791` parameters.

## Post-class practice & common pitfalls

- **Forgetting `model.eval()` during validation/inference**: causes batch-dependent predictions and corrupts running statistics.
- **Using `torch.optim.Adam(..., weight_decay=...)` thinking it is decoupled**: in PyTorch, `Adam` applies coupled L2 regularization; use `torch.optim.AdamW` for decoupled decay.
- **Keeping `bias=True` on a `Conv2d`/`Conv1d` immediately followed by BatchNorm**: the bias is canceled by BatchNorm's mean subtraction and wastes parameters.
- **Using `AdaptiveAvgPool1d(1)` for brief transient spikes**: averaging over `L=128` steps dilutes sparse spikes; `AdaptiveMaxPool1d(1)` preserves peak filter responses.
- **Randomly splitting windows across subjects**: leaks subject-specific scale/offset signatures into validation and test sets and inflates apparent accuracy.
