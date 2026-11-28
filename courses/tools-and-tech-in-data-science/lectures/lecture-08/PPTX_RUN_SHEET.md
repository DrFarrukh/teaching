# Lecture 8 — PPTX & Notebook Run Sheet (60 Slides · 19 Code Cells)

Every code slide displays the exact code and verbatim executed stdout captured from `lecture_8_v3.ipynb` (`outputs/cell_snapshots.json`). The deck builder checks the notebook SHA-256 hash so slides cannot drift out of sync with the notebook.

| Minutes | Slides | Cell(s) | Live Teaching Cue |
|---:|---|---|---|
| 0–10 | 1–5 | Cell 1 | Frame W12–W15 arc (ML Engineering → Text/Scale → Packaging → Evaluation). Run Cell 1 to confirm SHA-256 hashes. |
| 10–22 | 6–12 | Cells 2–4 | Walk the 6-step contract and translation table. Run Cells 2–3 (`pandas`) and Cell 4 (`DuckDB SQL`). |
| 22–30 | 13–15 | Cells 5–6 | Run Cell 5 (`PASS: max_abs_diff = 5.68e-14`), then Cell 6 & Slide 15 (186-day jump across the 2024 outage). |
| 30–46 | 16–21 | Cell 7 | Run Cell 7 autopsy. Check how many students have seen `StandardScaler().fit_transform(X)` before splitting. Highlight Bug 3 (`0.8816 -> 0.9110`) and Bug 5 (`get_dummies` missing 3 columns). |
| 46–60 | 22–28 | Cells 8–9 | Run Cell 8 (highlight 26.8% → 54.1% regime shift). Run Cell 9 (`TimeSeriesSplit` + `GroupKFold` zero-overlap pattern for student projects). |
| 60–76 | 29–38 | Cells 10–12 | Walk `ColumnTransformer` blueprint (Slide 31). Run Cells 10–12. **Pause on Slide 36–38:** discuss why RF wins AUC/PR/Brier yet loses F1@0.50 to L7 Rule! |
| 76–88 | 39–43 | Cells 13–14 | Run Cell 13 (prep 14–28 ms vs. RF fit 502 ms; measure before optimizing!). Run Cell 14 (5-fold CV stability). |
| 88–104 | 44–54 | Cells 15–17 | Run Cell 15 (Val-only 3:1 cost sweep: RF 348 → 226 beats Rule 266!). Run Cell 16 & Slide 51 (spring/monsoon 3–4× surge!). Run Cell 17 (permutation importance). |
| 104–112 | 55–58 | Cells 18–19 | Run Cell 18 (`joblib` save/reload + messy 1-row test). Run `predict_cli.py` live in terminal (Slide 57) and briefly open `app_preview_streamlit.py` as the W14 preview. |
| 112–120 | 59–60 | — | Review W13 project checkpoint and run 5-minute oral exit check. |

### If Running Short on Time
- Keep Cells 2–5, 7, 8, 10, 12, 15, 16, and 18 live; present Slides 14, 39–43, and 53–54 directly from the deck's captured outputs without re-running Cells 6, 13, 14, or 17.
- Never cut: `pandas == SQL` assertion (Slide 13), 5-bug autopsy (Slide 19–20), L7 Rule vs. default `0.50` vs. tuned `t*` (Slides 36, 47–49), or the spring/monsoon drift discovery (Slides 50–51).
