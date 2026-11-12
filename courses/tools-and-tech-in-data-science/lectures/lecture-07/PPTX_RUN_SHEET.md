# Lecture 7 — EDA as a quality and decision tool: slide-led run sheet

Use [outputs/CS808_Lecture_07_EDA_Quality_Decision_V3.pptx](outputs/CS808_Lecture_07_EDA_Quality_Decision_V3.pptx).
The deck has **30 slides** and **20 registered assets**. The notebook has **34 cells, including
23 code cells**, with saved outputs.

- Deck: `outputs/CS808_Lecture_07_EDA_Quality_Decision_V3.pptx`
- Notebook: `lecture_7_v3.ipynb`
- Data: `data/asset_days.csv`, `data/build_manifest.json`
- Analysis frame: `outputs/v3/analysis_frame.csv`
- Findings: `outputs/v3/eda_findings.csv`
- Plot log: `outputs/v3/eda_plot_log.csv`
- Memo: `outputs/v3/eda_memo.md`
- Slide alignment: `outputs/v3/slide_alignment.json`

Cell numbers below count every visible cell from 1, including Markdown. Run notebook code in
order; keep it open while returning to the slides. Timings include demonstration and discussion.

## 110-minute delivery

| Minutes | Slides | Notebook cells | Slide → notebook switch |
|---:|---|---|---|
| 0–5 | 1–2 | 1–2 | Frame the block; do not re-teach SQL |
| 5–12 | 3–4 | 3–4 | **Slide 3:** six questions; **slide 4:** asset-day and label |
| 12–24 | 5–6 | 6–8 | **Slide 5:** run 6–7; **slide 6:** run 8; event ≠ label |
| 24–36 | 7–10 | 10–13 | **Slide 7:** run 10; **slide 8:** run 12; **slide 9:** run 13; **slide 10:** run 11 |
| 36–50 | 11–14 | 15–18 | **Slide 11:** run 15; **slide 12:** run 16; **slide 13:** run 18; **slide 14:** run 17 |
| 50–62 | 15–16 | 20–21 | **Slide 15:** run 20; **slide 16:** run 21 |
| 62–76 | 17–18 | 23–24 | **Slide 17:** run 23; **slide 18:** run 24; ask for the control group |
| 76–88 | 19–22 | 26–27, 29 | **Slide 19:** run 27; **slide 20:** run 26; **slides 21–22:** run 29 |
| 88–98 | 23–25 | 31–33 | **Slide 23:** run 31; **slide 24:** run 32; **slide 25:** run 33 |
| 98–110 | 26–30 | — | Limits, reproducibility, in-class audit and exit check |
| 110–120 | — | — | Buffer and questions |

**Optional if time is short:** slides 9, 14, 18, 20 and 22 can be compressed. Do not omit the
denominator (slide 5), event-versus-label (slide 6), missingness (slide 10), the threshold
(slide 12), confounding (slide 13), the calibration step (slide 17), leakage (slide 19) or the
holdout (slide 21).

## Board checks

- **Denominator:** 17,526 raw rows = 17,520 asset-days + 6 copies.
- **Event versus label:** 88 failure days create 602 label-positive asset-days.
- **Prevalence:** 602 / 17,520 = 3.44%.
- **Missingness:** 614 offline asset-days fail at 4.89% versus 3.38% online.
- **Sentinels:** 14 vibration at 99.9 mm/s; 8 temperature at -999 °C.
- **Cost:** median $6,581, mean $7,429, p90 $13,118, skew 2.06, n = 88.
- **Threshold:** 2.1–2.2% below 3.5 mm/s; 4.8–5.0% above.
- **Pressure:** 1.6% / 2.9% / 5.8% across terciles; ages 17 / 25 / 31.
- **Correlations:** +0.09 pooled, +0.60 between assets, −0.04 within assets.
- **Sites:** S05 6.30% [5.48, 7.24]; S06 1.44% [1.07, 1.94].
- **Asset share:** S05 8/8 [67.6, 100]; S06 5/8 [30.6, 86.3].
- **Calibration:** group B 3.11 → 3.79 mm/s; group A 3.10 → 2.88.
- **Leakage:** 602/602 positives have a future code; 0/16,918 negatives do.
- **Holdout:** discovery 3.7% vs 2.5%; holdout 5.7% vs 2.9%.

## Expected results

| Check | Expected |
|---|---:|
| Raw rows | 17,526 |
| Unique asset-days | 17,520 |
| Duplicate copies | 6 |
| Assets / sites / days | 48 / 6 / 365 |
| Failure days | 88 |
| Label-positive rows | 602 |
| Prevalence | 3.44% |
| Offline asset-days | 614 |
| Vibration sentinels | 14 |
| Temperature sentinels | 8 |
| Repair-cost median | $6,581 |
| Repair-cost mean | $7,429 |
| Pooled pressure correlation | +0.09 |
| Between-asset correlation | +0.60 |
| Within-asset correlation | −0.04 |
| S05 asset-day failure rate | 6.30% |
| S06 asset-day failure rate | 1.44% |
| Registered slide assets | 20 |

These are fixture-specific results, not live constants. The utility is synthetic.

## Rebuild

From the course root, with the prepared Python environment and Node dependencies installed:

```bash
/home/qureshi/ds/bin/python "Lecture 7/build_teaching_data.py"
/home/qureshi/ds/bin/python "Lecture 7/build_lecture_7_notebook_v3.py"
/home/qureshi/ds/bin/python "Lecture 7/execute_lecture.py" --kernel python3
/home/qureshi/ds/bin/python "Lecture 7/export_v3_assets.py"
node "Lecture 7/build_slides_v3.mjs"
/home/qureshi/ds/bin/python "Lecture 7/validate_lecture_7.py"
```

The deck builder checks the notebook SHA-256 recorded in
`outputs/v3_figures/asset_manifest.json` and rejects stale assets.

## Claims and limits

- The dataset is synthetic; no real utility, customer or personal data are used.
- The label is a seven-day look-ahead, not a causal outcome.
- Site rates, pressure associations and the vibration threshold are descriptive.
- The calibration step is deliberately unrelated to the true failure hazard.
- No maintenance effect, failure probability, repair budget or production model is identified.
- Pacing and PowerPoint rendering were reviewed locally; classroom timing has not been piloted.
