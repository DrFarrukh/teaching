# Lecture 10 In-Class Workshop: Segment Interpretation & Scaling Audit (12 Minutes)

**Format:** Work in pairs or trios (no laptop required; use one notebook sheet).  
**Central Question:** *When there are no labels, what makes a discovered group real rather than an artefact of scaling or seed?*

---

## Audited Evidence Packet: 4-Hospital Clinical Cohort ($N = 920$)

An analyst ran $k$-means ($k = 3$) on three continuous clinical vitals (`Age`, `Blood_Pressure`, `Cholesterol`) **without using `Heart_Disease` labels**. Below are the resulting cluster profiles in **original units** under two different preprocessing choices:

### Table A — Standardized Features (*z*-Scored before $k$-Means)

| Cluster | $n$ (%) | Mean Age (yrs) | Mean BP (mmHg) | Mean Cholesterol (mg/dL) | Post-Hoc Disease % |
|---|---:|---:|---:|---:|---:|
| **Cluster 0** | 390 (42.4%) | 46.3 | 121.7 | 226.7 | 39.7% |
| **Cluster 1** | 134 (14.6%) | 53.9 | 135.9 | 333.2 | 57.5% |
| **Cluster 2** | 396 (43.0%) | 60.5 | 140.8 | 233.7 | 69.9% |

### Table B — Unstandardized Features (Raw Units before $k$-Means)

| Cluster | $n$ (%) | Mean Age (yrs) | Mean BP (mmHg) | Mean Cholesterol (mg/dL) | Post-Hoc Disease % |
|---|---:|---:|---:|---:|---:|
| **Cluster 0** | 255 (27.7%) | 51.8 | 131.1 | 193.3 | 41.2% |
| **Cluster 1** | 539 (58.6%) | 54.2 | 131.6 | 248.3 | 62.5% |
| **Cluster 2** | 126 (13.7%) | 54.2 | 135.4 | 337.4 | 53.2% |

**Stability & PCA Checks (Table A, $k=3$):**

- **Raw SDs:** Age = `9.4 yrs`, Blood Pressure = `18.4 mmHg`, Cholesterol = `51.8 mg/dL` (`86.2%` of unscaled variance).
- **Agreement (ARI):** Raw vs. Standardized = `0.20` | Ward vs. $k$-Means = `0.26` | 20 Random Seeds = `0.61 ± 0.25` | 80% Subsamples = `0.85 ± 0.22`.
- **Silhouette ($k=2..5$):** `0.257`, `0.266`, `0.274`, `0.244`.

---

## Your Deliverable: 4-Part Cluster Profile Sheet (1 Page)

1. **Name & Interpret Table A Segments**
   - Give each of the three segments in **Table A** a concise, clinically meaningful name in **original units** (never *z*-scores).
   - Identify which variable(s) drive separation between Cluster 1 and Cluster 2.

2. **Diagnose the Table B Reversal**
   - Why does **Cluster 2** in Table B have a *lower* post-hoc disease rate (`53.2%`) than **Cluster 1** (`62.5%`), even though its Cholesterol is much higher (`337.4` vs `248.3`)?
   - Explain in 1–2 sentences why unscaled Euclidean distance erased the Age/BP separation (`51.8` vs `54.2` vs `54.2`).

3. **Stability Verdict**
   - Given `ARI = 0.26` (Ward vs. $k$-means), `0.61` (seeds), and Silhouette $\approx 0.27$, are these three clusters **crisp biological islands** or **soft divisions of a continuous cloud**? What should the analyst report?

4. **Mandatory Refused Claim**
   - Complete this exact sentence: *"Even with standardized features and $k=3$, this unsupervised clustering does **not** support claiming that..."*
