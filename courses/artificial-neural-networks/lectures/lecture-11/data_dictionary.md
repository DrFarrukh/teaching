# Lecture 11 Synthetic Datasets — Data Dictionary

Both datasets in `lecture_11_experiments.py` are generated deterministically in memory from base seed `20261123`; no external files are downloaded.

---

## Dataset A — 16×16 4-Class Geometric Pattern Dataset (`make_pattern_dataset`)

Used in **Experiment 3** (`Plain-16` vs. `Plain-16 + BN` vs. `ResNet-16`).

| Field | Type / shape | Meaning |
|---|---|---|
| `imgs` | `float32`, `[N, 1, 16, 16]` | Grayscale synthetic image after background offset, Gaussian noise, and geometric pattern insertion, clamped to `[-2.0, 2.5]` |
| `labels` | `int64`, `[N]` | Class index in `{0, 1, 2, 3}` |

### Split definition

| Split | Samples | Generator seed | Use |
|---|---:|---:|---|
| `train` | `1,200` | `20261133` (`SEED + 10`) | Gradient updates |
| `val` | `400` | `20261134` (`SEED + 11`) | Checkpoint selection by highest validation accuracy |
| `test` | `400` | `20261135` (`SEED + 12`) | One-time held-out evaluation |

### Generation controls & class definitions

- Image size: `16 × 16`, single channel.
- Class balance: `torch.arange(n) % 4` shuffled per split (exact 25% per class).
- Background & noise: additive Gaussian noise (`noise_std = 0.55`), per-image background offset `U(-0.15, 0.15)`, per-image pattern contrast `c ~ U(0.60, 1.00)`.
- Classes:
  - `0` — Two horizontal bars at rows `r1 in [2, 5]` and `r2 in [9, 12]`, columns `2:14`.
  - `1` — Two vertical bars at columns `c1 in [2, 5]` and `c2 in [9, 12]`, rows `2:14`.
  - `2` — Two parallel diagonal stripes (`offset1 in [-4, 0]`, `offset2 = offset1 + 5`, rows `2..13`).
  - `3` — Cross centered at `(cy, cx) in [5, 10] × [5, 10]` with arm half-length `4` pixels.

### Leakage boundary

Each split uses an independent `torch.Generator` seed. `test` samples are never accessed during training, learning-rate scheduling, or checkpoint selection.

---

## Dataset B — 3-Channel 24-Subject Sensor Signal Dataset (`make_sensor_dataset`)

Used in **Experiment 4** (`Flattened MLP` vs. `Standard 1D CNN` vs. `Dilated 1D CNN`).

| Field | Type / shape | Meaning |
|---|---|---|
| `signals` | `float32`, `[720, 3, 128]` | 3-channel 128-step temporal sensor windows |
| `labels` | `int64`, `[720]` | Class index in `{0, 1, 2}` |
| `subjects` | `int64`, `[720]` | Subject identifier in `{0, ..., 23}` |

### Subject-grouped split definition (zero leakage)

- Generation seed: `20261163` (`SEED + 40`); subject permutation seed: `20261164` (`SEED + 41`).
- `24` subjects × `30` windows/subject = `720` total windows (`10` windows per class per subject via `w % 3`).

| Split | Subjects | Windows | Use |
|---|---:|---:|---|
| `train` | `16` | `480` | Gradient updates |
| `val` | `4` | `120` | Checkpoint selection by highest validation accuracy |
| `test` | `4` | `120` | One-time evaluation on unseen subjects |

Disjointness is enforced programmatically: `train_subjs`, `val_subjs`, and `test_subjs` are pairwise disjoint.

### Signal structure, nuisance factors & preprocessing

- **Per-subject nuisance factors**: per-channel scale `subj_scale ~ U(0.8, 1.2)` and per-channel DC offset `subj_offsets ~ N(0, 1.6^2)` applied identically across all windows of that subject.
- **Per-window noise & distractor**: additive noise `0.25 * N(0, 1)` on all 3 channels; random distractor Gaussian pulse on `Ch 2` (`1.2 * exp(-0.5 * ((t - t_dist) / 2.0)^2)`, `t_dist in [15, 109]`); random event onset `t0 in [14, 89]`.
- **Class definitions (`lag_steps = 16`)**:
  - `0` (**Coincident burst, lag 0**): Gaussian-windowed high-frequency sine burst (`f = 0.28`, `sigma = 1.8`, amplitude `2.0`) on both `Ch 0` and `Ch 1` at `t0`.
  - `1` (**Lobe $\rightarrow$ Spike, +16 lag**): `Ch 0` low-frequency cosine lobe (`f = 0.08`, `sigma = 1.6`, amplitude `2.0`) at `t0`, followed by `Ch 1` sharp Gaussian spike (`sigma = 0.8`, amplitude `2.2`) at `t0 + 16`.
  - `2` (**Spike $\rightarrow$ Lobe, -16 lag**): `Ch 1` sharp Gaussian spike (`sigma = 0.8`, amplitude `2.2`) at `t0`, followed by `Ch 0` low-frequency cosine lobe (`f = 0.08`, `sigma = 1.6`, amplitude `2.0`) at `t0 + 16`.
- **Per-window DC removal**: both `SensorMLP` and `SensorConv1D` apply `x = x - x.mean(dim=-1, keepdim=True)` inside `forward()`, removing subject-specific DC offsets using only the single window itself (zero cross-window or cross-subject statistics).
