# SE-801 Lecture 11: Modern CNNs & Practical Training Bridge

- **Course:** SE-801 Artificial Neural Networks (MSAI/MSEE)
- **Instructor:** Dr. Farrukh Qureshi (PNEC-NUST)
- **Total Slides:** 38
- **Deck File:** `slides.pptx`
- **Experiment Data Source:** `outputs/experiment_results.json` (seed=20261123, device=cuda, elapsed=12.16s)

---

## Slide 1 (Opening): Modern CNNs & Practical Training Bridge
*BatchNorm, residual gradient highways, AdamW, and 1D temporal filterbanks*

- Dr. Farrukh Qureshi | PNEC-NUST | SE-801 Lecture 11 (MSAI/MSEE) | Fall 2026

---

## Slide 2 (Opening): Five Graduate Learning Outcomes for Lecture 11
*From optimization geometry and normalization invariants to residual highways and temporal convolutions.*

- **1. AdamW Decoupled Decay:** Diagnose ill-conditioned valleys (κ = 40) and prove why L2 regularization couples with adaptive second moments in Adam while AdamW preserves isotropic weight shrinkage.
- **2. BatchNorm Invariants:** Derive weight-scale invariance BN(αWx) = BN(Wx), 1/α gradient scaling, bias cancellation in Conv2d(bias=False), and train() vs. eval() running-buffer contracts.
- **3. Residual Highways & 1×1:** Derive the multi-block residual Jacobian (+I identity term) and design 1×1 projection shortcuts when spatial resolution or channel width changes.
- **4. 1D Temporal Filterbanks:** Interpret Conv1d over (B, C, T) as learned FIR filters and compute dilated receptive fields R = 1 + (k − 1) Σ d_l for multi-channel sensor streams.
- **5. Controlled Evaluation:** Verify Deep-16 Plain vs. Plain+BN vs. ResNet-16 gradient norms and subject-grouped Conv1d generalization without data leakage.

---

## Slide 3 (Opening): The 150-Minute Route
*Five acts connecting PyTorch engineering discipline, normalization theory, ResNets, and 1D CNNs.*

| Time | Section | Focus |
| --- | --- | --- |
| 00:00–00:05 | Opening | Learning outcomes & the learning system chain (Slides 1–4) |
| 00:05–00:30 | Section 1 (25m) | Practical Training Bridge: Momentum, AdamW, nn.Module & state_dict (Slides 5–9) |
| 00:30–01:05 | Section 2 (35m) | Batch Normalization: scale invariance, tensor axes, bias=False, eval() (Slides 10–16) |
| 01:05–01:50 | Section 3 (45m) | Residual Networks: degradation, gradient highway, 1×1 projections (Slides 17–24) |
| 01:50–02:10 | Break (20m) | Mid-session break before temporal convolutions & live demo (Slide 25) |
| 02:10–02:35 | Section 4 (25m) | 1D CNNs as Temporal Filterbanks: (B, C, T), dilation, sensor split (Slides 26–30) |
| 02:35–02:55 | Section 5 (20m) | Controlled Deep-16 Evidence, Concept Check & Week 12 Checkpoint (Slides 31–36) |


---

## Slide 4 (Opening): The Learning System Chain
*What stays invariant across all deep learning vs. what Lecture 11 upgrades.*

- Chain: `data → model → logits → loss → gradient → update → eval`
- **Invariant Contract:** Data shapes & split hygiene; scalar differentiable loss; zero_grad() → backward() → step(); eval() + no_grad() at inference.
- **Lecture 11 Upgrades:** BatchNorm stabilizes intermediate activations; Residual skips add +I to gradients; AdamW decouples decay from curvature; Conv1d extends spatial filters to time.

---

## Slide 5 (Section 1): SECTION 1 · 00:05–00:30 — Practical Training Bridge
*Optimization conditioning, decoupled weight decay in AdamW, and reproducible PyTorch module contracts.*


---

## Slide 6 (Section 1): Condition Number, Momentum & AdamW Decoupled Decay
*Why isotropic SGD stalls in ill-conditioned valleys and why L2 ≠ decoupled weight decay in Adam.*

- Momentum: $v_t = \beta v_{t-1} + g_t$, $\theta_t = \theta_{t-1} - \eta v_t$
- AdamW: $\theta_t = (1 - \eta \lambda)\theta_{t-1} - \eta \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon}$
- Anisotropy ratio (small-grad / large-grad ratio vs. no-WD): Adam+L2 = 2.390, AdamW = 1.0.

---

## Slide 7 (Section 1): Evidence: Optimization Trajectories & AdamW Isotropy
*Quadratic valley (κ = 40, 40 steps) and 10-step Adam+L2 vs. AdamW weight decay audit.*

- Figure: `outputs/optimizer_trajectories.png`
- 40-step quadratic valley (κ = 40): SGD final loss = 0.0852, SGD+Momentum = 3.90e-5, Adam = 0.0092.
- Adam+L2 vs. AdamW large-gradient weight ratio = 1.1002; AdamW shrinks both coordinates identically (0.9005).

---

## Slide 8 (Section 1): Modular PyTorch & Checkpoint Reproducibility
*nn.Module parameters vs. register_buffer(), train()/eval() modes, and deterministic state_dict().*

- Code: `ResidualTinyNet` with `register_buffer`, `BatchNorm2d`, `AdaptiveAvgPool2d`, `state_dict()` save/load.
- Verified: 716 trainable parameters, 7 buffers, checkpoint max_abs_diff = 0.0.

---

## Slide 9 (Section 1): Quick Check: Three Distinct Loop Requirements
*Why optimizer.zero_grad(), model.eval(), and torch.no_grad() are not interchangeable.*

- **optimizer.zero_grad():** PyTorch accumulates gradients (+=) into param.grad across backward() calls. Failure if omitted: gradients from previous batches sum together, corrupting the step direction and effective learning rate.
- **model.eval():** Switches stateful layers: BatchNorm uses running_mean / running_var instead of batch stats; Dropout disables random masking. Failure if omitted: single-sample or small-batch inference drifts with batch composition.
- **torch.no_grad():** Disables autograd tape construction and intermediate activation caching for backward(). Failure if omitted: validation/inference wastes GPU memory and compute (OOM on large eval sets), even in eval() mode.

---

## Slide 10 (Section 2): SECTION 2 · 00:30–01:05 — Batch Normalization
*Stabilizing deep activation scales, weight-scale invariance, tensor axes, and train/eval buffer contracts.*


---

## Slide 11 (Section 2): Why Deep Networks Destabilize Without Normalization
*Multiplicative activation scale drift across depth degrades Jacobian conditioning.*

- Forward product of layer gains $\sigma_l \approx \prod_{i=1}^l g_i \sigma_0$ either collapses exponentially or explodes.
- 8-layer experiment (Layer 8 std): Kaiming 1.0× = 0.92; 0.65× = 0.043 (collapse); 1.45× = 18.09 (explosion); With BN (1.45×) = 0.59.

---

## Slide 12 (Section 2): BatchNorm Equations & Weight-Scale Invariance
*Forward invariance to positive weight scaling α > 0 and automatic 1/α gradient normalization.*

- $\mu_B = \frac{1}{m}\sum_{i=1}^m x_i$, $\sigma_B^2 = \frac{1}{m}\sum_{i=1}^m (x_i - \mu_B)^2$
- $\hat{x}_i = \frac{x_i - \mu_B}{\sqrt{\sigma_B^2 + \epsilon}}$, $y_i = \gamma \hat{x}_i + \beta$
- Weight-scale invariance ($\alpha = 3$): $\mathrm{BN}(\alpha W x) = \mathrm{BN}(W x)$ (max diff 8.82e-6); $\|\nabla_{\alpha W}\mathcal{L}\| / \|\nabla_W\mathcal{L}\| = 0.333334 \approx 1/3$.

---

## Slide 13 (Section 2): What BatchNorm Normalizes: Tensor Axes (N, C, H, W)
*Per-channel statistics across (N, H, W) vs. LayerNorm across (C, H, W).*

- Figure: `web_assets/bn_tensor_axes.png` (adapted from Wu & He, 2018).
- BatchNorm (`nn.BatchNorm2d`): normalizes each channel $C$ across $(N, H, W)$ — $m = N \cdot H \cdot W$ elements.
- LayerNorm (`nn.LayerNorm`): normalizes each sample $N$ across $(C, H, W)$ — batch-size independent.

---

## Slide 14 (Section 2): Parameter Efficiency & Conv2d(..., bias=False)
*Why convolutional bias cancels inside BatchNorm and how PyTorch tracks variance.*

- Bias cancellation: $(z + b) - \mu_B(z + b) = z - \mu_B(z)$ — conv bias is redundant before BN.
- Trainable BN parameters: $2C$ ($gamma \in \mathbb{R}^C, \beta \in \mathbb{R}^C$); non-trainable buffers: `running_mean` ($C$), `running_var` ($C$), `num_batches_tracked` (1).
- PyTorch convention: batch normalization uses biased variance ($\mathrm{ddof}=0$); `running_var` update uses unbiased Bessel-corrected variance ($\mathrm{ddof}=1$).

---

## Slide 15 (Section 2): Training vs. eval() & 4-Number Hand Calculation
*Exponential moving-average buffers at training time vs. frozen affine transform at eval().*

- Running update: $\hat{\mu}_{\text{run}} \leftarrow (1 - p)\hat{\mu}_{\text{run}} + p \mu_B$ (PyTorch default $p = \text{momentum} = 0.1$).
- Hand calculation ($\epsilon = 0, \gamma = 2, \beta = -1$): $x = [2, 4, 6, 8] \Rightarrow \mu_B = 5$, $\sigma_B^2 = 5$, $\hat{x} = [-1.342, -0.447, 0.447, 1.342]$, $y = [-3.683, -1.894, -0.106, 1.683]$.

---

## Slide 16 (Section 2): Evidence: BatchNorm Diagnostics & Mode Drift
*8-layer activation std stability, weight-scale invariance, and train() vs. eval() single-sample drift.*

- Figure: `outputs/batchnorm_diagnostics.png`
- Manual vs. nn.BatchNorm2d max_abs_diff = 9.54e-7.
- Single-sample output drift: eval() = 6.83e-8, train() bs=1 = 0.0518, train() bs=16 varied = 0.2468.

---

## Slide 17 (Section 3): SECTION 3 · 01:05–01:50 — Residual Networks & 1×1 Projections
*The degradation problem, identity skip connections, multi-block gradient highways, and projection shortcuts.*


---

## Slide 18 (Section 3): The Degradation Problem & Nested Function Classes
*Deeper plain networks suffer higher training error — not overfitting, but optimization failure.*

- Figure: `web_assets/functionclasses.png` (D2L Fig. 8.6.1).
- Degradation: adding layers to a plain CNN increases *training* loss (not just validation loss).
- Nested function classes $\mathcal{F}_1 \subseteq \mathcal{F}_2 \subseteq \dots \subseteq \mathcal{F}_6$ require each added block to easily represent the identity function.

---

## Slide 19 (Section 3): The Residual Block: Learning the Perturbation F(x)
*Reparameterize the desired mapping H(x) as H(x) = F(x; θ) + x.*

- Figure: `web_assets/residual-block.png` (D2L Fig. 8.6.2).
- Forward map: $\mathbf{y} = \sigma(F(\mathbf{x}; \theta) + \mathbf{x})$ (post-activation ResNet v1).
- Zeroing weights in $F$ leaves $\mathbf{y} = \sigma(\mathbf{x}) = \mathbf{x}$ (for $\mathbf{x} \ge 0$), making identity effortless.

---

## Slide 20 (Section 3): Multi-Block Gradient Highway
*Why unrolling L − ℓ residual blocks creates a direct additive path for backpropagation.*

- Forward unrolling: $\mathbf{x}_L = \mathbf{x}_\ell + \sum_{i=\ell}^{L-1} F(\mathbf{x}_i; \theta_i)$
- Backward chain rule: $\frac{\partial \mathcal{L}}{\partial \mathbf{x}_\ell} = \frac{\partial \mathcal{L}}{\partial \mathbf{x}_L} \left( I + \frac{\partial}{\partial \mathbf{x}_\ell} \sum_{i=\ell}^{L-1} F(\mathbf{x}_i; \theta_i) \right)$
- The identity matrix $I$ prevents multiplicative gradient decay across depth.

---

## Slide 21 (Section 3): The 1×1 Convolution: Per-Pixel Channel Mixing
*A linear projection across channels at each spatial location (h, w) without spatial mixing.*

- Figure: `web_assets/conv-1x1.png` (D2L Fig. 7.4.2).
- Maps $(N, C_{\text{in}}, H, W) \to (N, C_{\text{out}}, H, W)$ (or $(H/s, W/s)$ with stride $s$).
- Parameter count (with `bias=False`): $C_{\text{out}} \times C_{\text{in}}$ — independent of spatial kernel size.

---

## Slide 22 (Section 3): Projection Shortcuts When Shapes Change
*Identity skip when (C, H, W) match; 1×1 conv + stride when channels or resolution change.*

- Figure: `web_assets/resnet-block.png` (D2L Fig. 8.6.3).
- Case A (same shape): $\mathbf{y} = \sigma(F(\mathbf{x}) + \mathbf{x})$ — zero extra parameters.
- Case B (downsampling / channel change): $\mathbf{y} = \sigma(F(\mathbf{x}) + \mathrm{BN}(\mathrm{Conv}_{1\times 1, s=2}(\mathbf{x})))$.

---

## Slide 23 (Section 3): ResNet-18 Architecture Overview
*Repeated residual stages paired with Global Average Pooling (GAP) instead of large FC layers.*

- Figure: `web_assets/resnet18-90.png` (D2L Fig. 8.6.4).
- Architecture: Stem → 4 residual stages (channels 64 → 128 → 256 → 512, downsampling at stage entry) → Global Average Pooling → Linear classifier.
- GAP replaces millions of flattened FC parameters with a single (N, 512) spatial average.

---

## Slide 24 (Section 3): Exercise: Stride-2 Residual Block Shape & Parameter Trace
*Trace input [4, 32, 16, 16] → [4, 64, 8, 8] and count all trainable parameters (bias=False).*

- Trace `[4, 32, 16, 16]` through stride-2 residual block (`bias=False`): output `[4, 64, 8, 8]`.
| Layer / Operation | Output Shape | Trainable Parameter Count |
| --- | --- | --- |
| conv1 (3×3, 32→64, s=2, p=1) + bn1 | [4, 64, 8, 8] | 32×64×3×3 + 2×64 = 18,432 + 128 = 18,560 |
| conv2 (3×3, 64→64, s=1, p=1) + bn2 | [4, 64, 8, 8] | 64×64×3×3 + 2×64 = 36,864 + 128 = 36,992 |
| shortcut (1×1, 32→64, s=2) + bn_s | [4, 64, 8, 8] | 32×64×1×1 + 2×64 = 2,048 + 128 = 2,176 |
| Add + ReLU (out + shortcut) | [4, 64, 8, 8] | 0 trainable parameters |
| Total Trainable Parameters | [4, 64, 8, 8] | 57,728 (57,344 conv weights + 384 BN γ, β) |


---

## Slide 25 (Break): Break (20 Minutes)
*Return for 1D CNNs and the Deep-16 vs. ResNet-16 live experiment.*


---

## Slide 26 (Section 4): SECTION 4 · 02:10–02:35 — 1D CNNs as Temporal Filterbanks
*From spatial images to (B, C, T) sensor streams, FIR filters, and exponentially growing dilated receptive fields.*


---

## Slide 27 (Section 4): From Images to Time Series: (B, C, T) & FIR Filterbanks
*Each Conv1d output channel slides a k-tap temporal kernel across time T.*

- Figure: `web_assets/conv1d.png` (D2L Ch. 15).
- PyTorch tensor contract: `(B, C, T)` = `(batch, channels/sensors, time_steps)` (note: RNNs/Transformers often use `(B, T, C)`).
- Signal processing view: each output channel is a learned $k$-tap FIR filterbank across $C_{\text{in}}$ input channels.

---

## Slide 28 (Section 4): Multichannel 1D Conv & Dilated Receptive Fields
*Exponential receptive field growth without pooling loss or extra parameters.*

- Figure: `web_assets/conv1d-channel.png` (D2L Ch. 15).
- Dilated receptive field formula: $R = 1 + (k - 1)\sum_{l=1}^L d_l$.
- With $k=5, L=3$: $d=(1,1,1) \Rightarrow R = 13$; $d=(1,2,4) \Rightarrow R = 29$ at identical parameter count (WaveNet / TCN principle).

---

## Slide 29 (Section 4): Synthetic Sensor Benchmark & Subject-Grouped Split
*720 windows × (3 channels, 128 steps) across 24 subjects with lag = 16 steps.*

- Figure: `outputs/conv1d_sensor_signals.png`
- Dataset: shape (720, 3, 128), 24 subjects, split 480/120/120 with zero subject overlap.
- Class signature depends on a 16-step cross-channel lag (> RF=13, < RF=29) after per-window DC removal.

---

## Slide 30 (Section 4): 1D CNN Results & Bridge to Week 13 (RNNs/LSTMs)
*Matched parameter budgets (~5.8K–6.1K) reveal inductive bias and receptive-field limits.*

- Figure: `outputs/conv1d_results.png`
| Model | Params | RF | Train Acc | Val Acc | Test Acc |
| --- | --- | --- | --- | --- | --- |
| Flattened MLP | 6063 | Global (fixed T) | 99.6% | 62.5% | 54.2% |
| Standard 1D CNN (d=1,1,1) | 5791 | 13 steps | 89.4% | 76.7% | 65.8% |
| Dilated 1D CNN (d=1,2,4) | 5791 | 29 steps | 100.0% | 100.0% | 100.0% |

- Bridge to Week 13: Conv1d has a fixed finite receptive field; variable-length & unbounded state motivate RNNs / LSTMs / GRUs.

---

## Slide 31 (Section 5): SECTION 5 · 02:35–02:55 — Controlled Evidence & Checkpoint
*Deep-16 Plain vs. Plain+BN vs. ResNet-16 ablation, gradient norms, concept check, and Week 12 checkpoint.*


---

## Slide 32 (Section 5): Controlled Experiment: Deep-16 Plain vs. BN vs. ResNet-16
*Deep16CNN (8 two-conv blocks + stem = 17 conv layers, 16 ch, 30 epochs, AdamW lr=0.002).*

- Architecture: `Deep16CNN` (17 conv layers, 16 channels); dataset 1200/400/400.
| Model | Params | Best Val | Test Acc | Train Loss | Block-1 Grad | B1 / B8 Ratio |
| --- | --- | --- | --- | --- | --- | --- |
| Plain-16 (No BN, No Skip) | 37,348 | 25.0% | 25.0% | 1.3863 | 5.48e-9 | 5.08e-6 |
| Plain-16 + BN (No Skip) | 37,620 | 96.5% | 95.0% | 0.0376 | 0.825 | 6.23 |
| ResNet-16 (BN + Skip) | 37,620 | 97.7% | 96.7% | 0.0042 | 0.467 | 2.19 |


---

## Slide 33 (Section 5): Evidence: Convergence Curves Across 30 Epochs
*Training loss and validation accuracy for Plain-16, Plain-16+BN, and ResNet-16.*

- Figure: `outputs/plain_vs_resnet_curves.png`
- Plain-16 stays stuck at 1.3863 (ln 4); ResNet-16 reaches 0.0042 train loss and 97.7% best val accuracy.

---

## Slide 34 (Section 5): Evidence: Layer-Wise Gradient Highway Across Blocks 1–8
*Log-scale gradient norms from shallowest (block_1) to deepest (block_8).*

- Figure: `outputs/layer_gradient_norms.png`
- Plain-16 block_1 / block_8 ratio = 5.08e-6 (vanishing); ResNet-16 stays balanced (2.19, block_1 = 0.467 vs. block_8 = 0.214).

---

## Slide 35 (Section 5): Concept Check & Week 12 Project Checkpoint
*Verify these four engineering standards before submitting your Week 12 project milestone.*

- 1. Subject/Time-Safe Split: zero subject/patient/session overlap across train/val/test.
- 2. Non-Neural / Simple Baseline: e.g., logistic regression, linear/MLP baseline on identical split.
- 3. First Neural Result: modern CNN/ResNet/Conv1d trained with AdamW, logged curves, and saved `state_dict()`.
- 4. Verified Inference Contract: `model.eval()` + `torch.no_grad()` + deterministic checkpoint reload.

---

## Slide 36 (Section 5): Synthesis: Five Principles of Modern CNN Engineering
*Connecting optimization, normalization, residual topology, and temporal convolutions.*

- **1. Decouple Decay (AdamW):** Use AdamW so weight decay shrinks all weights isotropically rather than coupling with √v̂ₜ.
- **2. Normalize & Omit Bias:** BatchNorm enforces weight-scale invariance (1/α gradient scaling), cancels conv bias, and requires eval() for frozen buffers.
- **3. Add Identity Highways:** Residual skips inject +I into the multi-block Jacobian, preventing vanishing gradients in deep networks.
- **4. Project with 1×1 Convs:** 1×1 convolutions mix channels per pixel to align dimensions at stride-2 stage transitions.
- **5. Match Receptive Field to Lag:** Conv1d models temporal patterns as FIR filterbanks; dilated kernels expand receptive field exponentially without extra parameters.

---

## Slide 37 (Reserve): Reserve 1: Pre-Activation ResNet (He et al., 2016)
*Moving BN → ReLU before Conv creates an unobstructed identity path.*

- Post-activation (v1): `Conv → BN → ReLU → Conv → BN → (+ x) → ReLU`
- Pre-activation (v2): `BN → ReLU → Conv → BN → ReLU → Conv → (+ x)`
- Result: pure identity mapping $\mathbf{x}_L = \mathbf{x}_\ell + \sum_{i=\ell}^{L-1} F(\mathbf{x}_i)$ enables training 1,000+ layer networks cleanly.

---

## Slide 38 (Reserve): Reserve 2: Bottleneck Block (1×1 → 3×3 → 1×1)
*Parameter and MAC reduction at 256 channels using 1×1 squeeze/expand projections.*

- Standard two-layer `3×3` block at 256 channels: `1,179,648` conv weights.
- Bottleneck `1×1 (256→64) → 3×3 (64→64) → 1×1 (64→256)`: `69,632` conv weights (~16.9× reduction in both parameters and MACs at fixed H×W).

---
