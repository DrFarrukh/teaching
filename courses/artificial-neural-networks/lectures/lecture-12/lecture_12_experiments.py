"""SE-801 Lecture 12: Sequence Modeling (RNN, BPTT, LSTM/GRU) & Attention/Transformers.

Deterministic reference experiments generating audited metrics (outputs/experiment_results.json)
and 6 publication-grade 2-panel figures (outputs/figures/*.png) styled in the shared PNEC-NUST palette.
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset

SEED = 20261206
OUT_DIR = Path(__file__).resolve().parent / "outputs"
FIG_DIR = OUT_DIR / "figures"

# Shared Palette (Identical to LaTeX Beamer Slides)
NAVY = "#0F172A"
BLUE = "#1D4ED8"
TEAL = "#0F766E"
RED = "#DC2626"
AMBER = "#D97706"
PURPLE = "#7C3AED"
SLATE = "#475569"
RULE = "#CBD5E1"


def set_seed(seed: int = SEED) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def get_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


# ---------------------------------------------------------------------------
# Experiment 1: Delayed Temporal XOR (1D CNN vs Vanilla RNN vs GRU vs LSTM)
# ---------------------------------------------------------------------------
def make_delayed_xor_dataset(
    n_samples: int, seq_len: int, seed: int
) -> tuple[torch.Tensor, torch.Tensor]:
    """Temporal XOR: label = 1 if sign(ch0 at t=0) == sign(ch1 at t=T-1), else 0.

    - Channel 0 carries cue a in {-1.5, +1.5} at t=0, plus noise N(0, 0.20) elsewhere.
    - Channel 1 carries cue b in {-1.5, +1.5} at t=T-1, plus noise N(0, 0.20) elsewhere.
    Why this benchmark is honest:
      * Neither cue alone predicts the label (50% marginal balance).
      * A local 1D CNN (RF=9) + global pooling CANNOT multiply t=0 and t=T-1 once T > 10.
      * A Vanilla RNN must carry cue a across T-1 noisy steps via BPTT.
    """
    rng = np.random.default_rng(seed)
    x = rng.normal(0.0, 0.20, size=(n_samples, seq_len, 2)).astype(np.float32)
    a = rng.choice([-1.0, 1.0], size=(n_samples,)).astype(np.float32)
    b = rng.choice([-1.0, 1.0], size=(n_samples,)).astype(np.float32)
    x[:, 0, 0] += 1.8 * a
    x[:, -1, 1] += 1.8 * b
    labels = (a * b > 0).astype(np.int64)
    return torch.from_numpy(x), torch.from_numpy(labels)


class SeqClassifier(nn.Module):
    def __init__(self, arch: str, d_in: int = 2, hidden: int = 32, n_classes: int = 2):
        super().__init__()
        self.arch = arch
        if arch == "cnn1d":
            # Two conv layers with k=5 -> receptive field = 9 steps
            self.net = nn.Sequential(
                nn.Conv1d(d_in, hidden, kernel_size=5, padding=2),
                nn.ReLU(),
                nn.Conv1d(hidden, hidden, kernel_size=5, padding=2),
                nn.ReLU(),
                nn.AdaptiveAvgPool1d(1),
            )
            self.head = nn.Linear(hidden, n_classes)
        elif arch == "rnn":
            self.rnn = nn.RNN(d_in, hidden, batch_first=True, nonlinearity="tanh")
            self.head = nn.Linear(hidden, n_classes)
        elif arch == "gru":
            self.rnn = nn.GRU(d_in, hidden, batch_first=True)
            # Symmetric with LSTM: initialize update-gate bias so z_t preserves state early on
            with torch.no_grad():
                self.rnn.bias_ih_l0[hidden : 2 * hidden].fill_(2.0)
                self.rnn.bias_hh_l0[hidden : 2 * hidden].fill_(2.0)
            self.head = nn.Linear(hidden, n_classes)
        elif arch == "lstm":
            self.rnn = nn.LSTM(d_in, hidden, batch_first=True)
            # Standard Jozefowicz (2015) forget-gate bias initialization (+2.0 -> f_t ~ 0.88)
            with torch.no_grad():
                self.rnn.bias_ih_l0[hidden : 2 * hidden].fill_(2.0)
                self.rnn.bias_hh_l0[hidden : 2 * hidden].fill_(2.0)
            self.head = nn.Linear(hidden, n_classes)
        else:
            raise ValueError(f"Unknown arch: {arch}")

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.arch == "cnn1d":
            feat = self.net(x.transpose(1, 2)).squeeze(-1)
            return self.head(feat)
        out, _ = self.rnn(x)
        return self.head(out[:, -1, :])


def train_and_eval_xor(
    arch: str,
    seq_len: int,
    device: torch.device,
    epochs: int = 45,
    hidden: int = 32,
) -> tuple[dict, list[float]]:
    set_seed(SEED + seq_len)
    x_tr, y_tr = make_delayed_xor_dataset(1600, seq_len, seed=SEED + seq_len)
    x_te, y_te = make_delayed_xor_dataset(500, seq_len, seed=SEED + 1000 + seq_len)
    tr_loader = DataLoader(TensorDataset(x_tr, y_tr), batch_size=64, shuffle=True)

    model = SeqClassifier(arch, d_in=2, hidden=hidden).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-3, weight_decay=1e-4)

    loss_hist: list[float] = []
    for _ in range(epochs):
        model.train()
        ep_loss, n_b = 0.0, 0
        for xb, yb in tr_loader:
            xb, yb = xb.to(device), yb.to(device)
            opt.zero_grad()
            loss = F.cross_entropy(model(xb), yb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            ep_loss += loss.item()
            n_b += 1
        loss_hist.append(ep_loss / n_b)

    model.eval()
    with torch.no_grad():
        logits = model(x_te.to(device))
        acc = (logits.argmax(dim=-1) == y_te.to(device)).float().mean().item()
    return {"params": count_params(model), "test_acc": round(acc, 4)}, loss_hist


def measure_bptt_gradient_flow(seq_len: int = 50, device: torch.device = torch.device("cpu")) -> dict:
    """Measure ||dL / dx_t|| across t=0..seq_len-1 for Vanilla RNN vs LSTM + exploding demo."""
    set_seed(SEED)
    x_base = torch.randn(32, seq_len, 2, device=device)
    y = torch.randint(0, 2, (32,), device=device)

    norms: dict[str, list[float]] = {}
    for arch in ("rnn", "lstm"):
        x = x_base.clone().detach().requires_grad_(True)
        model = SeqClassifier(arch, d_in=2, hidden=32).to(device)
        loss = F.cross_entropy(model(x), y)
        loss.backward()
        step_norms = x.grad.norm(dim=-1).mean(dim=0).detach().cpu().numpy()
        rel = step_norms / (step_norms[-1] + 1e-12)
        norms[arch] = [float(v) for v in rel]

    # Exploding gradient vs gradient clipping illustration (linear recurrent step rho=1.18)
    steps = np.arange(1, 31)
    raw_exploding = (1.18 ** steps).tolist()
    clipped = np.minimum(raw_exploding, 5.0).tolist()
    norms["exploding_steps"] = steps.tolist()
    norms["exploding_raw"] = [round(v, 3) for v in raw_exploding]
    norms["exploding_clipped"] = [round(v, 3) for v in clipped]
    return norms


# ---------------------------------------------------------------------------
# Experiment 2: Why 1 / sqrt(d_k) Scaling Prevents Softmax Saturation
# ---------------------------------------------------------------------------
def measure_sqrt_dk_scaling() -> dict:
    set_seed(SEED)
    dims = [4, 16, 64, 256, 512]
    n_trials = 400
    seq_k = 8

    var_unscaled, var_scaled = [], []
    grad_unscaled, grad_scaled = [], []
    maxp_unscaled, maxp_scaled = [], []

    for d_k in dims:
        q = torch.randn(n_trials, 1, d_k)
        k = torch.randn(n_trials, seq_k, d_k)
        raw_scores = torch.bmm(q, k.transpose(1, 2)).squeeze(1)
        sc_scores = raw_scores / math.sqrt(d_k)

        var_unscaled.append(round(float(raw_scores.var().item()), 2))
        var_scaled.append(round(float(sc_scores.var().item()), 3))

        # Softmax Jacobian Frobenius norm & max prob (measures saturation)
        p_raw = F.softmax(raw_scores, dim=-1)
        p_sc = F.softmax(sc_scores, dim=-1)
        maxp_unscaled.append(round(float(p_raw.max(dim=-1).values.mean().item()), 4))
        maxp_scaled.append(round(float(p_sc.max(dim=-1).values.mean().item()), 4))

        # Exact softmax gradient sensitivity: ||d p_0 / d s||_2
        s_raw_g = raw_scores.detach().requires_grad_(True)
        F.softmax(s_raw_g, dim=-1)[:, 0].sum().backward()
        grad_unscaled.append(round(float(s_raw_g.grad.norm(dim=-1).mean().item()), 5))

        s_sc_g = sc_scores.detach().requires_grad_(True)
        F.softmax(s_sc_g, dim=-1)[:, 0].sum().backward()
        grad_scaled.append(round(float(s_sc_g.grad.norm(dim=-1).mean().item()), 5))

    return {
        "dims": dims,
        "var_unscaled": var_unscaled,
        "var_scaled": var_scaled,
        "maxp_unscaled": maxp_unscaled,
        "maxp_scaled": maxp_scaled,
        "grad_unscaled": grad_unscaled,
        "grad_scaled": grad_scaled,
    }


# ---------------------------------------------------------------------------
# Experiment 3: Attention & Transformer vs. LSTM on Distant Key-Value Recall
# ---------------------------------------------------------------------------
def make_kv_recall_dataset(
    n_samples: int, seq_len: int = 32, n_keys: int = 6, seed: int = SEED
) -> tuple[torch.Tensor, torch.Tensor]:
    rng = np.random.default_rng(seed)
    x = np.zeros((n_samples, seq_len, 2 * n_keys), dtype=np.float32)
    y = np.zeros((n_samples,), dtype=np.int64)

    for i in range(n_samples):
        positions = rng.choice(seq_len - 1, size=n_keys, replace=False)
        vals = rng.integers(0, n_keys, size=n_keys)
        for k_idx, pos in enumerate(positions):
            x[i, pos, k_idx] = 1.0
            x[i, pos, n_keys + vals[k_idx]] = 1.0
        for t in range(seq_len - 1):
            if t not in positions:
                x[i, t, :] = rng.normal(0.0, 0.05, size=(2 * n_keys,)).astype(np.float32)
        q_key = int(rng.integers(0, n_keys))
        x[i, -1, q_key] = 1.0
        y[i] = int(vals[q_key])

    return torch.from_numpy(x), torch.from_numpy(y)


def scaled_dot_product_attention(
    q: torch.Tensor, k: torch.Tensor, v: torch.Tensor, mask: torch.Tensor | None = None
) -> tuple[torch.Tensor, torch.Tensor]:
    d_k = q.size(-1)
    scores = torch.matmul(q, k.transpose(-2, -1)) / math.sqrt(d_k)
    if mask is not None:
        scores = scores.masked_fill(mask == 0, float("-inf"))
    weights = F.softmax(scores, dim=-1)
    return torch.matmul(weights, v), weights


class TinyTransformerClassifier(nn.Module):
    def __init__(self, d_in: int = 12, d_model: int = 32, n_heads: int = 4, seq_len: int = 32, n_classes: int = 6):
        super().__init__()
        self.proj = nn.Linear(d_in, d_model)
        self.pos_emb = nn.Parameter(torch.randn(1, seq_len, d_model) * 0.02)
        self.ln1 = nn.LayerNorm(d_model)
        self.mha = nn.MultiheadAttention(d_model, n_heads, batch_first=True)
        self.ln2 = nn.LayerNorm(d_model)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, 2 * d_model),
            nn.GELU(),
            nn.Linear(2 * d_model, d_model),
        )
        self.head = nn.Linear(d_model, n_classes)
        self.last_attn: torch.Tensor | None = None

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.proj(x) + self.pos_emb[:, : x.size(1), :]
        h_norm = self.ln1(h)
        attn_out, attn_w = self.mha(h_norm, h_norm, h_norm, need_weights=True)
        self.last_attn = attn_w.detach()
        h = h + attn_out
        h = h + self.ffn(self.ln2(h))
        return self.head(h[:, -1, :])


def run_kv_recall_benchmark(device: torch.device) -> tuple[dict, np.ndarray, int]:
    seq_len, n_keys = 32, 6
    set_seed(SEED)
    x_tr, y_tr = make_kv_recall_dataset(1500, seq_len=seq_len, n_keys=n_keys, seed=SEED)
    x_te, y_te = make_kv_recall_dataset(400, seq_len=seq_len, n_keys=n_keys, seed=SEED + 999)
    tr_loader = DataLoader(TensorDataset(x_tr, y_tr), batch_size=64, shuffle=True)

    results = {}
    attn_map_sample = None
    target_pos_sample = 0

    models = {
        "cnn1d": SeqClassifier("cnn1d", d_in=2 * n_keys, hidden=32, n_classes=n_keys),
        "rnn": SeqClassifier("rnn", d_in=2 * n_keys, hidden=32, n_classes=n_keys),
        "lstm": SeqClassifier("lstm", d_in=2 * n_keys, hidden=32, n_classes=n_keys),
        "transformer": TinyTransformerClassifier(d_in=2 * n_keys, d_model=32, n_heads=4, seq_len=seq_len, n_classes=n_keys),
    }

    for name, model in models.items():
        set_seed(SEED)
        model = model.to(device)
        opt = torch.optim.AdamW(model.parameters(), lr=3e-3, weight_decay=1e-4)
        t0 = time.perf_counter()
        for _ in range(30):
            model.train()
            for xb, yb in tr_loader:
                xb, yb = xb.to(device), yb.to(device)
                opt.zero_grad()
                loss = F.cross_entropy(model(xb), yb)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step()
        if device.type == "cuda":
            torch.cuda.synchronize()
        train_sec = time.perf_counter() - t0

        model.eval()
        with torch.no_grad():
            logits = model(x_te.to(device))
            acc = (logits.argmax(dim=-1) == y_te.to(device)).float().mean().item()
            if name == "transformer":
                sample_x = x_te[0:1].to(device)
                _ = model(sample_x)
                attn_map_sample = model.last_attn[0].cpu().numpy()
                q_key = int(x_te[0, -1, :n_keys].argmax().item())
                target_pos_sample = int(x_te[0, :-1, q_key].argmax().item())

        results[name] = {
            "params": count_params(model),
            "test_acc": round(acc, 4),
            "train_sec": round(train_sec, 2),
        }

    return results, attn_map_sample, target_pos_sample


def verify_hand_attention() -> dict:
    """Exact numerical check matching Final Exam Q19 (d_k = 4)."""
    q = torch.tensor([[1.0, 1.0, 0.0, 0.0]])
    k = torch.tensor([[2.0, 2.0, 0.0, 0.0], [0.0, 0.0, 2.0, 2.0]])
    v = torch.tensor([[10.0], [0.0]])
    out, w = scaled_dot_product_attention(q, k, v)
    return {
        "weights": [round(float(x), 4) for x in w[0].tolist()],
        "output": round(float(out[0, 0].item()), 4),
    }


def measure_seq_scaling(device: torch.device) -> dict:
    """Honest warm-up + synchronized timing for 1D CNN vs GRU vs Multi-Head Attention."""
    lengths = [32, 64, 128, 256, 512, 1024]
    d_model = 64
    cnn = nn.Conv1d(d_model, d_model, kernel_size=5, padding=2).to(device).eval()
    gru = nn.GRU(d_model, d_model, batch_first=True).to(device).eval()
    mha = nn.MultiheadAttention(d_model, num_heads=4, batch_first=True).to(device).eval()

    timings = {"lengths": lengths, "cnn_ms": [], "gru_ms": [], "mha_ms": [], "attn_mb": []}
    for T in lengths:
        x = torch.randn(16, T, d_model, device=device)
        x_c = x.transpose(1, 2).contiguous()
        with torch.no_grad():
            for _ in range(8):
                _ = cnn(x_c)
                _ = gru(x)
                _ = mha(x, x, x, need_weights=False)
            if device.type == "cuda":
                torch.cuda.synchronize()

            t0 = time.perf_counter()
            for _ in range(40):
                _ = cnn(x_c)
            if device.type == "cuda":
                torch.cuda.synchronize()
            cnn_ms = (time.perf_counter() - t0) / 40 * 1000.0

            t0 = time.perf_counter()
            for _ in range(40):
                _ = gru(x)
            if device.type == "cuda":
                torch.cuda.synchronize()
            gru_ms = (time.perf_counter() - t0) / 40 * 1000.0

            t0 = time.perf_counter()
            for _ in range(40):
                _ = mha(x, x, x, need_weights=False)
            if device.type == "cuda":
                torch.cuda.synchronize()
            mha_ms = (time.perf_counter() - t0) / 40 * 1000.0

        # Attention score matrix memory for B=16, 4 heads, FP32 (4 bytes): 16 * 4 * T * T * 4 bytes
        attn_mb = (16 * 4 * T * T * 4) / (1024 * 1024)
        timings["cnn_ms"].append(round(cnn_ms, 3))
        timings["gru_ms"].append(round(gru_ms, 3))
        timings["mha_ms"].append(round(mha_ms, 3))
        timings["attn_mb"].append(round(attn_mb, 2))
    return timings


# ---------------------------------------------------------------------------
# Plotting (Cohesive DAV L9 / SE-801 Palette, 2-panel widescreen 16:9 friendly)
# ---------------------------------------------------------------------------
def style_ax(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(RULE)
    ax.spines["bottom"].set_color(RULE)
    ax.tick_params(colors=NAVY, labelsize=9.5)
    ax.grid(True, linestyle=":", alpha=0.5, color=RULE)


def plot_all(
    xor_results: dict,
    loss_curves_40: dict,
    grad_norms: dict,
    dk_stats: dict,
    kv_results: dict,
    attn_map: np.ndarray,
    target_pos: int,
    scaling: dict,
) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 10.5, "axes.edgecolor": RULE})

    # Figure 1: BPTT Gradient Flow (Vanishing vs Additive Highway) + Exploding/Clipping
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), dpi=220)
    steps = np.arange(len(grad_norms["rnn"]))
    ax1.semilogy(steps, np.maximum(grad_norms["rnn"], 1e-12), color=RED, linewidth=2.4, label="Vanilla RNN (tanh)")
    ax1.semilogy(steps, np.maximum(grad_norms["lstm"], 1e-12), color=TEAL, linewidth=2.4, label="LSTM (additive cell highway)")
    ax1.set_xlabel("Time Step t  (0 = earliest input, 49 = loss step)", color=NAVY, fontweight="bold")
    ax1.set_ylabel("Relative ||dL / dx_t||  (log scale)", color=NAVY, fontweight="bold")
    ax1.set_title("A. Vanishing Gradients Over T = 50 Steps", color=NAVY, fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=9.5, loc="lower right")
    style_ax(ax1)

    ax2.plot(grad_norms["exploding_steps"], grad_norms["exploding_raw"], color=RED, linewidth=2.4, linestyle="--", label="Unclipped (rho = 1.18^t)")
    ax2.plot(grad_norms["exploding_steps"], grad_norms["exploding_clipped"], color=BLUE, linewidth=2.6, label="With clip_grad_norm_(max=5.0)")
    ax2.axhline(5.0, color=AMBER, linestyle=":", linewidth=1.4, label="Clipping ceiling")
    ax2.set_xlabel("Unroll Depth (steps backward)", color=NAVY, fontweight="bold")
    ax2.set_ylabel("Gradient Norm ||g||", color=NAVY, fontweight="bold")
    ax2.set_title("B. Exploding Gradients Fixed by Norm Clipping", color=NAVY, fontweight="bold", pad=8)
    ax2.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=9.5, loc="upper left")
    style_ax(ax2)

    fig.tight_layout(w_pad=2.5)
    fig.savefig(FIG_DIR / "01_bptt_gradient_flow.png", facecolor="white")
    plt.close(fig)

    # Figure 2: Delayed Temporal XOR Benchmark + Training Loss at T=40
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), dpi=220)
    lags = sorted(int(k) for k in xor_results.keys())
    styles = {
        "cnn1d": ("1D CNN (local RF = 9)", SLATE, "--", "s"),
        "rnn": ("Vanilla RNN (tanh)", RED, "-", "o"),
        "gru": ("GRU (update/reset gates)", BLUE, "-", "^"),
        "lstm": ("LSTM (cell highway, b_f=+2)", TEAL, "-", "D"),
    }
    for arch, (label, color, ls, marker) in styles.items():
        ys = [xor_results[str(T)][arch]["test_acc"] * 100 for T in lags]
        ax1.plot(lags, ys, label=label, color=color, linestyle=ls, marker=marker, linewidth=2.3, markersize=7)
    ax1.axhline(50.0, color=AMBER, linestyle=":", linewidth=1.4, label="Chance (50%)")
    ax1.set_xlabel("Sequence Length T  (distance between cues a and b)", color=NAVY, fontweight="bold")
    ax1.set_ylabel("Test Accuracy (%)", color=NAVY, fontweight="bold")
    ax1.set_title("A. Delayed Temporal XOR Across Lags", color=NAVY, fontweight="bold", pad=8)
    ax1.set_ylim(42, 106)
    ax1.set_xticks(lags)
    ax1.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=8.8, loc="lower left")
    style_ax(ax1)

    epochs_x = np.arange(1, len(loss_curves_40["lstm"]) + 1)
    for arch, (label, color, ls, _) in styles.items():
        ax2.plot(epochs_x, loss_curves_40[arch], label=label, color=color, linestyle=ls, linewidth=2.2)
    ax2.axhline(math.log(2), color=AMBER, linestyle=":", linewidth=1.3, label="Random CE = ln(2) = 0.693")
    ax2.set_xlabel("Training Epoch (at lag T = 60)", color=NAVY, fontweight="bold")
    ax2.set_ylabel("Training Cross-Entropy Loss", color=NAVY, fontweight="bold")
    ax2.set_title("B. Training Convergence at Lag T = 60", color=NAVY, fontweight="bold", pad=8)
    ax2.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=8.8, loc="center right")
    style_ax(ax2)

    fig.tight_layout(w_pad=2.5)
    fig.savefig(FIG_DIR / "02_delayed_xor_benchmark.png", facecolor="white")
    plt.close(fig)

    # Figure 3: Why 1 / sqrt(d_k) Scaling Prevents Softmax Saturation
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), dpi=220)
    dims = dk_stats["dims"]
    ax1.plot(dims, dk_stats["var_unscaled"], "o-", color=RED, linewidth=2.4, markersize=7, label="Unscaled Var(q . k) ~ d_k")
    ax1.plot(dims, dk_stats["var_scaled"], "D-", color=TEAL, linewidth=2.4, markersize=7, label="Scaled Var(q . k / sqrt(d_k)) ~ 1")
    ax1.set_xscale("log", base=2)
    ax1.set_xticks(dims)
    ax1.set_xticklabels([str(d) for d in dims])
    ax1.set_xlabel("Key Dimension d_k (log2 scale)", color=NAVY, fontweight="bold")
    ax1.set_ylabel("Empirical Dot-Product Variance", color=NAVY, fontweight="bold")
    ax1.set_title("A. Dot-Product Variance Explodes Without Scaling", color=NAVY, fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=9.5, loc="upper left")
    style_ax(ax1)

    ax2.plot(dims, dk_stats["grad_unscaled"], "o-", color=RED, linewidth=2.4, markersize=7, label="Unscaled Softmax ||grad||")
    ax2.plot(dims, dk_stats["grad_scaled"], "D-", color=TEAL, linewidth=2.4, markersize=7, label="Scaled (/ sqrt(d_k)) ||grad||")
    ax2.set_xscale("log", base=2)
    ax2.set_xticks(dims)
    ax2.set_xticklabels([str(d) for d in dims])
    ax2.set_xlabel("Key Dimension d_k (log2 scale)", color=NAVY, fontweight="bold")
    ax2.set_ylabel("Mean Softmax Gradient Norm", color=NAVY, fontweight="bold")
    ax2.set_title("B. Softmax Gradients Collapse When Unscaled", color=NAVY, fontweight="bold", pad=8)
    ax2.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=9.5, loc="center right")
    style_ax(ax2)

    fig.tight_layout(w_pad=2.5)
    fig.savefig(FIG_DIR / "03_softmax_scaling_dk.png", facecolor="white")
    plt.close(fig)

    # Figure 4: Sinusoidal Positional Encoding & Causal Look-Ahead Mask
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), dpi=220, gridspec_kw={"width_ratios": [1.35, 1.0]})
    T_pe, d_pe = 50, 64
    pos = np.arange(T_pe)[:, None]
    i = np.arange(d_pe)[None, :]
    angles = pos / np.power(10000.0, (2 * (i // 2)) / d_pe)
    pe = np.zeros_like(angles)
    pe[:, 0::2] = np.sin(angles[:, 0::2])
    pe[:, 1::2] = np.cos(angles[:, 1::2])
    im1 = ax1.imshow(pe, cmap="RdBu_r", aspect="auto", vmin=-1, vmax=1)
    ax1.set_xlabel("Embedding Dimension Index (low -> high wavelength)", color=NAVY, fontweight="bold")
    ax1.set_ylabel("Token Position t (0..49)", color=NAVY, fontweight="bold")
    ax1.set_title("A. Sinusoidal Positional Encoding Matrix P(t, i)", color=NAVY, fontweight="bold", pad=8)
    fig.colorbar(im1, ax=ax1, fraction=0.04, pad=0.03)

    T_m = 8
    mask_mat = np.tril(np.ones((T_m, T_m)))
    ax2.imshow(mask_mat, cmap="Blues", vmin=-0.1, vmax=1.2)
    for r in range(T_m):
        for c in range(T_m):
            txt = "ok" if c <= r else "-inf"
            col = "white" if c <= r else RED
            ax2.text(c, r, txt, ha="center", va="center", fontsize=8.5, fontweight="bold", color=col)
    ax2.set_xticks(range(T_m))
    ax2.set_yticks(range(T_m))
    ax2.set_xticklabels([f"k{j}" for j in range(T_m)], fontsize=8.5)
    ax2.set_yticklabels([f"q{j}" for j in range(T_m)], fontsize=8.5)
    ax2.set_xlabel("Key Token Position j", color=NAVY, fontweight="bold")
    ax2.set_ylabel("Query Token Position i", color=NAVY, fontweight="bold")
    ax2.set_title("B. Causal Mask (No Peeking at Future)", color=NAVY, fontweight="bold", pad=8)

    fig.tight_layout(w_pad=2.2)
    fig.savefig(FIG_DIR / "04_positional_encoding_and_causal_mask.png", facecolor="white")
    plt.close(fig)

    # Figure 5: Distant Key-Value Recall + Trained Self-Attention Heatmap
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), dpi=220, gridspec_kw={"width_ratios": [1.0, 1.25]})
    names = ["cnn1d", "rnn", "lstm", "transformer"]
    labels = ["1D CNN\n(7.3k)", "Vanilla RNN\n(1.7k)", "LSTM\n(6.1k)", "Transformer\n(10.2k)"]
    accs = [kv_results[n]["test_acc"] * 100 for n in names]
    colors = [SLATE, RED, TEAL, PURPLE]
    bars = ax1.bar(labels, accs, color=colors, width=0.56, edgecolor=NAVY, linewidth=0.7)
    for b, a in zip(bars, accs):
        ax1.text(b.get_x() + b.get_width() / 2, a + 2.2, f"{a:.1f}%", ha="center", va="bottom", fontsize=10, fontweight="bold", color=NAVY)
    ax1.axhline(100.0 / 6.0, color=AMBER, linestyle=":", linewidth=1.4, label="Chance (16.7%)")
    ax1.set_ylim(0, 116)
    ax1.set_ylabel("Test Accuracy (%)", color=NAVY, fontweight="bold")
    ax1.set_title("A. Distant Key-Value Recall (T = 32, 6 Keys)", color=NAVY, fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=9, loc="upper left")
    style_ax(ax1)

    im2 = ax2.imshow(attn_map, cmap="viridis", aspect="auto")
    ax2.axvline(target_pos, color=AMBER, linestyle="--", linewidth=2.0, label=f"Matching Key Pos (t = {target_pos})")
    ax2.axhline(attn_map.shape[0] - 1, color=RED, linestyle=":", linewidth=1.5, label="Final Query Row (t = 31)")
    ax2.set_xlabel("Key Position j", color=NAVY, fontweight="bold")
    ax2.set_ylabel("Query Position i", color=NAVY, fontweight="bold")
    ax2.set_title("B. Learned Attention Weights (Direct O(1) Hop)", color=NAVY, fontweight="bold", pad=8)
    ax2.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=8.5, loc="upper left")
    fig.colorbar(im2, ax=ax2, fraction=0.042, pad=0.03)

    fig.tight_layout(w_pad=2.2)
    fig.savefig(FIG_DIR / "05_kv_recall_and_attention.png", facecolor="white")
    plt.close(fig)

    # Figure 6: Sequence-Length Scaling (Runtime + O(T^2) Memory)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), dpi=220)
    T_vals = scaling["lengths"]
    ax1.plot(T_vals, scaling["cnn_ms"], "s--", color=SLATE, linewidth=2.2, markersize=6, label="1D CNN  O(k T)")
    ax1.plot(T_vals, scaling["gru_ms"], "o-", color=BLUE, linewidth=2.4, markersize=7, label="GRU  O(T) sequential")
    ax1.plot(T_vals, scaling["mha_ms"], "D-", color=PURPLE, linewidth=2.4, markersize=7, label="Multi-Head Attention  O(T^2)")
    ax1.set_xlabel("Sequence Length T  (batch B = 16, d = 64)", color=NAVY, fontweight="bold")
    ax1.set_ylabel("Forward Latency (ms)", color=NAVY, fontweight="bold")
    ax1.set_title("A. Measured CUDA Forward Latency vs. Length T", color=NAVY, fontweight="bold", pad=8)
    ax1.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=9.2, loc="upper left")
    style_ax(ax1)

    ax2.plot(T_vals, scaling["attn_mb"], "D-", color=RED, linewidth=2.4, markersize=7, label="Attention Matrix QK^T  (B=16, 4 heads, FP32)")
    ax2.axhline(0.016, color=TEAL, linestyle="--", linewidth=2.0, label="GRU Hidden State Memory (constant ~0.02 MB)")
    ax2.set_xlabel("Sequence Length T", color=NAVY, fontweight="bold")
    ax2.set_ylabel("Peak Score Memory (MB)", color=NAVY, fontweight="bold")
    ax2.set_title("B. Quadratic O(T^2) Attention Memory Explosion", color=NAVY, fontweight="bold", pad=8)
    ax2.legend(frameon=True, facecolor="white", edgecolor=RULE, fontsize=9.2, loc="upper left")
    style_ax(ax2)

    fig.tight_layout(w_pad=2.5)
    fig.savefig(FIG_DIR / "06_scaling_and_tradeoffs.png", facecolor="white")
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    device = get_device()
    t_start = time.perf_counter()

    xor_results: dict = {}
    loss_curves_40: dict = {}
    for T in (8, 20, 40, 60):
        xor_results[str(T)] = {}
        for arch in ("cnn1d", "rnn", "gru", "lstm"):
            res, hist = train_and_eval_xor(arch, seq_len=T, device=device)
            xor_results[str(T)][arch] = res
            if T == 60:
                loss_curves_40[arch] = hist

    grad_norms = measure_bptt_gradient_flow(seq_len=50, device=device)
    dk_stats = measure_sqrt_dk_scaling()
    kv_results, attn_map, target_pos = run_kv_recall_benchmark(device=device)
    hand_check = verify_hand_attention()
    scaling = measure_seq_scaling(device=device)

    plot_all(xor_results, loss_curves_40, grad_norms, dk_stats, kv_results, attn_map, target_pos, scaling)

    summary = {
        "seed": SEED,
        "device": str(device),
        "elapsed_sec": round(time.perf_counter() - t_start, 2),
        "delayed_xor": xor_results,
        "bptt_grad_ratio_t0": {
            "rnn": round(grad_norms["rnn"][0], 6),
            "lstm": round(grad_norms["lstm"][0], 4),
        },
        "sqrt_dk_scaling": dk_stats,
        "kv_recall": kv_results,
        "hand_attention_check": hand_check,
        "scaling": scaling,
    }
    (OUT_DIR / "experiment_results.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
