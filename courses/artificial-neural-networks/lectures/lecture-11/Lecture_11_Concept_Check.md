# SE-801 Lecture 11 Concept Check (MSAI / MSEE)

Include all derivations, tensor shapes, and parameter calculations explicitly.

1. **AdamW Decoupled Weight Decay vs. Coupled L2.**
   Write the parameter update equations for **Adam + L2** and **AdamW** with learning rate $\eta$ and decay coefficient $\lambda$. Explain why coupled L2 fails to apply uniform weight shrinkage across parameters with anisotropic gradient magnitudes (e.g., $g_1 = 10.0$ vs. $g_2 = 0.1$), whereas AdamW preserves isotropic decay.

2. **BatchNorm Hand Calculation & `bias=False`.**
   A single feature channel contains the 4 activations $x = [2, 4, 6, 8]$. Using PyTorch training-mode BatchNorm (`unbiased=False`) with $\gamma = 2$, $\beta = -1$, and $\varepsilon \to 0$:
   - **(a)** Compute the batch mean $\mu_B$, biased variance $\sigma_B^2$, normalized activations $\hat{x}$, and final outputs $y$.
   - **(b)** Prove algebraically why a `Conv2d` layer immediately preceding `BatchNorm2d` should set `bias=False`.

3. **The `model.train()` vs. `model.eval()` Inference Bug.**
   A deployed CNN classifier uses `BatchNorm2d` and exhibits non-deterministic predictions for the same test image depending on what other images are placed in the inference batch, or drifts when evaluated at `batch_size=1`.
   - **(a)** Identify the root cause in terms of BatchNorm's batch vs. running statistics.
   - **(b)** Explain what happens at `batch_size=1` for `BatchNorm2d` with spatial size $H \times W = 8 \times 8$ versus $H \times W = 1 \times 1$ (or `BatchNorm1d` on `[1, C]`).

4. **BatchNorm Weight-Scale Invariance.**
   Consider $y = \operatorname{BN}(Wx)$ in training mode (with $\varepsilon \to 0$) and a positive scalar $\alpha > 0$.
   - **(a)** Prove that $\operatorname{BN}(\alpha W x) = \operatorname{BN}(W x)$.
   - **(b)** Using the chain rule on $\mathcal{L}(\alpha W) = \mathcal{L}(W)$, prove that $\|\nabla_{\alpha W}\mathcal{L}\|_2 = \frac{1}{\alpha}\|\nabla_W \mathcal{L}\|_2$, and explain why this stabilizes deep gradient flow.

5. **Multi-Block ResNet Gradient Highway.**
   Given residual blocks $\mathbf{x}_{l+1} = \mathbf{x}_l + \mathcal{F}(\mathbf{x}_l, \mathcal{W}_l)$ for $l = \ell, \dots, L-1$:
   - **(a)** Unroll $\mathbf{x}_L$ in terms of $\mathbf{x}_\ell$ and derive $\frac{\partial \mathcal{L}}{\partial \mathbf{x}_\ell}$.
   - **(b)** Explain why vanishing gradients across depth are structurally mitigated compared to a plain network $\mathbf{x}_{l+1} = \sigma(W_l \mathbf{x}_l)$.

6. **$1\times 1$ Stride-2 Projection Shortcut.**
   A ResNet stage downsamples an input tensor from `[4, 32, 16, 16]` to `[4, 64, 8, 8]`. Specify the exact `Conv2d` and `BatchNorm2d` configuration for the $1\times 1$ projection shortcut, verify the output tensor shape using the convolution output-size formula, and compute the exact number of trainable parameters in the projection shortcut (assuming `bias=False` on `Conv2d`).

7. **Dilated `Conv1d` Receptive Field Design (250 Hz ECG/EMG).**
   You are designing a stride-1 `Conv1d` feature extractor for 3-channel ECG/EMG windows sampled at $f_s = 250\text{ Hz}$ ($\Delta t = 4\text{ ms}$ per sample). Physiological coupling between channels spans at least $240\text{ ms}$ ($60$ sample steps, requiring a receptive field $R \ge 61$ samples). Using kernel size $k = 5$ and exponential dilation $d_l = 2^{l-1}$:
   - **(a)** Find the minimum number of layers $L$ needed to achieve $R \ge 61$ using $R = 1 + (k-1)\sum_{l=1}^L d_l$, and report the exact receptive field $R$ and temporal span in milliseconds.
   - **(b)** Specify the exact padding $p_l$ at each layer $l$ to preserve the sequence length $T$.
   - **(c)** Compare the parameter count of your $L$-layer dilated stack (with constant width $C = 24$, `bias=False`) against a single non-dilated `Conv1d` layer with equivalent kernel size $k_{\text{eq}} = R$.

8. **Subject-Grouped Split Validity.**
   In a 24-subject wearable-sensor benchmark (`30` windows/subject, `720` total), a student uses a random 80/20 window-level split instead of a subject-grouped split, achieving `99%` test accuracy with a flattened MLP that drops to `54%` on unseen subjects. Explain the exact mechanism of leakage and why subject-grouped splitting is mandatory for evaluating generalization.
