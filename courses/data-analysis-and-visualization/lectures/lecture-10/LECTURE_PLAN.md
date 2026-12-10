# Lecture 10: Unsupervised Structure Discovery — Clustering, PCA & Stability Forensics

**Course:** AI-854 Data Analysis and Visualization (MS AI — EE & CS Cohort)  
**Date:** Wednesday, December 9, 2026 (Week 13)  
**Duration:** 120 minutes (6:30 – 8:30 PM, optional 5–8 min break)  
**Core Question:** *When there are no labels, what makes a discovered group real rather than an artefact of scaling or seed?*

---

## Structure Overview (Three Sections)

| Section | Time | Focus |
|---|---|---|
| **Section 1** | 6:30–7:20 (50 min) | The Unsupervised Trap; Euclidean distance & $z$-score standardization; $k$-means objective & Voronoi partitions; choosing $k$ (Elbow, Silhouette, domain judgment); profiling in **original units**; brief Ward hierarchical comparison via Adjusted Rand Index (ARI); PCA (variance explained, scree, loadings, biplot, linear/unscaled limits); 4-check Stability Forensics protocol. |
| *Break* | 7:20–7:28 (8 min) | Short break |
| **Section 2a** | 7:28–7:56 (28 min) | **Clinical Forensics (`4-Hospital Cohort`, $N=920$):** Scale distortion (`Cholesterol` = 86.2% of unscaled variance vs. `Age` = 2.9%); unscaled vs. standardized $k=3$ ($\text{ARI}=0.20$); why raw clustering reverses risk interpretation; original-unit clinical phenotypes; unscaled vs. standardized PCA scree & biplot (74.4% in 2D); stability forensics ($\text{ARI}_{\text{sub}}=0.85$, $\text{ARI}_{\text{seed}}=0.61$, $\text{ARI}_{\text{Ward}}=0.26$). |
| **Section 2b** | 7:56–8:14 (18 min) | **Wearable Sensor Forensics (`ASL-IMU-10×5`, $N=2{,}496$):** 5 kinematic summary features; Gyro Peak (51.5%) & Acc Range (39.7%) swamping Acc RMS (0.07%); standardized PCA biplot revealing 3 kinematic regimes that cut across all 10 users ($\text{ARI}_{\text{subject}}=0.001$); high seed/subsample stability (0.84 / 0.94) vs. scaling collapse (0.29). |
| **Section 3** | 8:14–8:30 (16 min) | **Workshop & Checklist:** 12-minute *Segment Interpretation & Scaling Audit* (`activity_segment_interpretation.pdf`) + 6-item Unsupervised Forensics Checklist + Week 14 & Friday Dec 11 Project Resubmission reminder. |

---

## Learning Outcomes

By the end of Lecture 10, students can:
1. Explain why unstandardized Euclidean distance and unscaled PCA are hijacked by large-variance units and apply $z$-score standardization before distance-based methods.
2. Fit $k$-means, evaluate $k$ using Elbow (WCSS), Silhouette scores, and domain judgment, and recognize when low Silhouette ($\approx 0.27$) indicates a soft continuum rather than separated islands.
3. Profile and name clusters in **original physical units** rather than standardized $z$-scores.
4. Interpret PCA scree plots, loadings, and biplots while respecting PCA's linear and unsupervised limits.
5. Audit cluster stability across random seeds, 80% subsamples, Ward hierarchical comparison, and scaling changes using the Adjusted Rand Index (ARI), and write an explicit **refused claim**.

---

## Explicitly Excluded (Depth Ceiling)
- DBSCAN, GMM, and spectral clustering
- Full matrix / eigenvector derivations of PCA
- Extensive hierarchical dendrogram interpretation

---

## Audited Real-Data Anchors (`outputs/results.json`)

- **4-Hospital Clinical Cohort ($N=920$, `Age`, `Blood_Pressure`, `Chol_clean`):**
  - Raw SDs: Age `9.4 yrs` (2.9% var), BP `18.4 mmHg` (10.9% var), Chol `51.8 mg/dL` (86.2% var).
  - Standardized $k=3$ original-unit profiles: C0 Younger/Low-BP (`n=390`, 46.3 yrs, 121.7 mmHg, 226.7 mg/dL, 39.7% disease); C1 High-Chol (`n=134`, 53.9 yrs, 135.9 mmHg, 333.2 mg/dL, 57.5% disease); C2 Older/Hypertensive (`n=396`, 60.5 yrs, 140.8 mmHg, 233.7 mg/dL, 69.9% disease).
  - Stability ARI: Subsample `0.85 ± 0.22`, Seed `0.61 ± 0.25`, Ward `0.26`, Raw vs. Scaled `0.20`.
- **ASL-IMU-10×5 ($N=2{,}496$, 5 kinematic features):**
  - Standardized PCA: PC1 `57.2%`, PC2 `16.5%`.
  - Stability ARI: Subsample `0.94 ± 0.10`, Seed `0.84 ± 0.13`, Ward `0.52`, Raw vs. Scaled `0.29`, vs. Subject ID `0.001`.
