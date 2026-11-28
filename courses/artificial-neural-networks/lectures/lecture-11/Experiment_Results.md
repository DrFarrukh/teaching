# SE-801 Lecture 11 Experiment Results

## Reference run metadata

- Reference script: `lecture_11_experiments.py`
- Seed: `20261123`
- Device: `cuda`
- Total elapsed time: `10.66 s`
- Results artifact: `outputs/experiment_results.json`

---

## Experiment 1 — Practical Training Bridge

### 1A. Ill-conditioned quadratic optimization ($\kappa = 40$)

- Objective: $f(x, y) = \frac{1}{2}(0.2 x^2 + 8 y^2)$, initial point `(4.0, 1.0)`, `40` optimization steps.

| Optimizer | Final loss | Final $(x, y)$ |
|---|---:|---|
| `SGD (lr=0.18)` | `0.085169` (`8.5169e-02`) | `(0.922872, 5.4715e-15)` |
| `SGD+Momentum (lr=0.14, beta=0.75)` | `0.000039` (`3.9004e-05`) | `(-0.018867, -0.000923)` |
| `Adam (lr=0.35)` | `0.009237` (`9.2373e-03`) | `(0.298914, -0.008693)` |

### 1B. Adam + L2 vs. AdamW under anisotropic gradients

- Protocol: `lr = 0.1`, `weight_decay = 0.1`, `steps = 10`, `init_weights = [1.0, 1.0]`, `grad_scales = [10.0, 0.1]` with alternating sign.

| Optimizer | Final `[w1, w2]` | Ratio vs. no-WD `[r1, r2]` | Anisotropy ratio (`w1 / w2`) |
|---|---|---|---:|
| `Adam (wd=0.0)` | `[0.845461, 0.845461]` | `[1.000000, 1.000000]` | `1.000000` |
| `Adam + L2 (wd=0.1)` | `[0.837558, 0.350514]` | `[0.990653, 0.414583]` | `2.389514` |
| `AdamW (wd=0.1)` | `[0.761310, 0.761310]` | `[0.900467, 0.900467]` | `1.000000` |

- Large-gradient parameter ratio (`w1_L2 / w1_AdamW`): `1.100154` (coupled L2 under-shrinks the large-gradient parameter and over-shrinks the small-gradient parameter).

### 1C. `ResidualTinyNet` checkpoint reload verification

- Trainable parameters: `716`
- `checkpoint_max_abs_diff` (`outputs/demo_checkpoint.pt`, reloaded with `weights_only=True` in `eval()` mode): `0.0`
- Registered buffers: `input_scale` `[]`, `stem_bn.running_mean` `[8]`, `stem_bn.running_var` `[8]`, `stem_bn.num_batches_tracked` `[]`, `res_bn.running_mean` `[8]`, `res_bn.running_var` `[8]`, `res_bn.num_batches_tracked` `[]`.
- Shape trace: `input` `[4, 1, 16, 16]` $\rightarrow$ `stem (Conv+BN+ReLU)` `[4, 8, 16, 16]` $\rightarrow$ `res_block (Conv+BN+Skip+ReLU)` `[4, 8, 16, 16]` $\rightarrow$ `AdaptiveAvgPool2d+Flatten` `[4, 8]` $\rightarrow$ `Linear head` `[4, 4]`.

---

## Experiment 2 — BatchNorm Mechanics & Scale Invariance

- From-scratch `manual_batch_norm_2d` vs. `nn.BatchNorm2d` max abs diff (`[16, 8, 12, 12]`, `eps=1e-5`): `9.536743e-07`.
- Weight-scale invariance ($\alpha = 3.0$, `Conv2d(4, 8, 3, padding=1, bias=False)` + `BatchNorm2d(8)`):
  - Forward output max abs diff: `8.821487e-06`
  - Unscaled weight gradient norm: `932.454773`
  - Scaled ($\alpha = 3.0$) weight gradient norm: `310.818848`
  - Measured gradient-norm ratio: `0.333334` (expected $1/\alpha = 0.333333$)

### 8-layer post-ReLU activation standard deviations (`depth=8`, `channels=32`)

| Configuration | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `No BN (Kaiming 1.0x)` | `0.7982` | `0.8193` | `0.7568` | `0.7051` | `0.7118` | `0.7757` | `0.8659` | `0.9205` |
| `No BN (0.65x scale)` | `0.5186` | `0.3460` | `0.2036` | `0.1177` | `0.0821` | `0.0583` | `0.0472` | `0.0429` |
| `No BN (1.45x scale)` | `1.1578` | `1.7234` | `2.3225` | `3.1698` | `4.6028` | `7.2803` | `11.7854` | `18.0923` |
| `With BN (1.45x scale)` | `0.5848` | `0.5848` | `0.5885` | `0.5844` | `0.5897` | `0.5943` | `0.5917` | `0.5896` |

### Single-sample output L2 drift vs. `eval()` reference (`SmallBNNet`)

| Mode / batch setting | Mean drift | Std |
|---|---:|---:|
| `eval()` across 20 varied `bs=16` batches | `6.828570e-08` | — |
| `train()` at `bs=1` (single sample alone) | `0.051759` | — |
| `train()` across 20 varied `bs=16` batches | `0.246805` | `0.101417` |

---

## Experiment 3 — 16-Layer Deep CNN Degradation & Gradient Highway

- Dataset: `16×16` 1-channel 4-class noisy geometric patterns (`train = 1,200`, `val = 400`, `test = 400`).
- Architecture & protocol: `Deep16CNN` (`8` two-conv blocks = `16` block convs + `1` stem conv = `17` total conv layers, `channels = 16`), `30` epochs, `batch_size = 128`, `AdamW(lr=0.002, weight_decay=0.0001)`, `CosineAnnealingLR(T_max=30)`, checkpoint selected by highest validation accuracy.

| Model | Params | Best val acc | Test acc | Final train loss | `block_1 / block_8` grad ratio |
|---|---:|---:|---:|---:|---:|
| `Plain-16 (No BN, No Skip)` | `37,348` | `25.00%` | `25.00%` | `1.386299` | `5.0801e-06` |
| `Plain-16 + BN (No Skip)` | `37,620` | `97.00%` | `94.50%` | `0.037777` | `6.230800` |
| `ResNet-16 (BN + Skip)` | `37,620` | `97.25%` | `96.00%` | `0.004135` | `2.187053` |

### Initialization per-block gradient L2 norms (`conv1.weight.grad`)

| Model | `block_1` | `block_2` | `block_3` | `block_4` | `block_5` | `block_6` | `block_7` | `block_8` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Plain-16 (No BN, No Skip)` | `5.4757e-09` | `4.8040e-09` | `2.1738e-08` | `1.6765e-07` | `1.4086e-06` | `1.7717e-05` | `2.2612e-04` | `1.0779e-03` |
| `Plain-16 + BN (No Skip)` | `0.825051` | `0.513042` | `0.348889` | `0.239329` | `0.166815` | `0.121717` | `0.095668` | `0.132415` |
| `ResNet-16 (BN + Skip)` | `0.467361` | `0.279687` | `0.262474` | `0.194855` | `0.183860` | `0.216578` | `0.184387` | `0.213694` |

---

## Experiment 4 — 1D CNN as Learned FIR Filterbank & Dilated Receptive Field

- Dataset: `(720, 3, 128)` across `24` subjects (`30` windows/subject), strict subject-grouped split (`16` train = `480` windows / `4` val = `120` windows / `4` test = `120` windows), `lag_steps = 16`, per-window DC removal `x - x.mean(dim=-1, keepdim=True)`.
- Protocol: `40` epochs, `batch_size = 32`, `AdamW(lr=0.003, weight_decay=0.0001)`, `CosineAnnealingLR(T_max=40)`, checkpoint selected by highest validation accuracy.

| Model | Params | Receptive field | Train acc | Val acc | Test acc |
|---|---:|---:|---:|---:|---:|
| `Flattened MLP` | `6,063` | `None` (Global) | `99.58%` | `62.50%` | `54.17%` |
| `Standard 1D CNN (d=1,1,1; RF=13)` | `5,791` | `13` | `89.38%` | `76.67%` | `65.83%` |
| `Dilated 1D CNN (d=1,2,4; RF=29)` | `5,791` | `29` | `100.00%` | `100.00%` | `100.00%` |

---

## Interpretation & evidence boundaries

- **Experiment 1**: Demonstrates conditioning ($\kappa = 40$), AdamW decoupling on a 2-parameter anisotropic problem, and `state_dict()` determinism; it does not benchmark wall-clock throughput or large-scale language/vision optimizer tuning.
- **Experiment 2**: Verifies exact training-mode BatchNorm math, $1/\alpha$ gradient scaling, and `eval()` stability on controlled synthetic tensors; it does not evaluate `LayerNorm` or `GroupNorm` training accuracy on downstream tasks.
- **Experiment 3**: Isolates vanishing gradients and optimization degradation in a 16-layer CNN on `16×16` synthetic patterns over `30` epochs; it does not establish ImageNet-scale generalization or large-depth (`>100` layers) pre-activation behavior.
- **Experiment 4**: Isolates temporal receptive-field coverage ($\text{RF}=13 < 16$ vs. $\text{RF}=29 > 16$) under zero-leakage subject grouping and per-window DC removal; it does not establish clinical robustness on real EEG/IMU/ECG recordings with variable sampling rates or missing channels.
