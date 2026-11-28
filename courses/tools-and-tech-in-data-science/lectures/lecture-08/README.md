# CS-808 Lecture 8 — Classical ML as Engineering

**Real Islamabad Pak-EPA PM2.5 + Meteostat Airport Weather (2018–2026) · Week 12 · 60 Slides · 19 Executed Cells**

> **Central question:** *Can a `scikit-learn` pipeline beat our 1-line Lecture 7 rule without leakage—and how do we engineer it so it handles unseen inputs cleanly and reproduces end to end?*

## Key Deliverables

| File | Purpose |
|---|---|
| [outputs/CS808_Lecture_08_Classical_ML_Engineering_V3.pptx](outputs/CS808_Lecture_08_Classical_ML_Engineering_V3.pptx) | 60-slide single-column white/blue deck with embedded notebook code, captured outputs, 15 full-width figures, and speaker notes |
| [outputs/CS808_Lecture_08_Classical_ML_Engineering_V3.pdf](outputs/CS808_Lecture_08_Classical_ML_Engineering_V3.pdf) | PDF export of the 60-slide deck |
| [lecture_8_v3.ipynb](lecture_8_v3.ipynb) | Fully executed offline teaching notebook (27 cells: 19 code, 8 markdown) |
| [LECTURE_PLAN.md](LECTURE_PLAN.md) | Outcomes, timing, and audited numerical results |
| [PPTX_RUN_SHEET.md](PPTX_RUN_SHEET.md) | Slide-to-cell live pacing and cut guide |
| [predict_cli.py](predict_cli.py) | Working zero-dependency CLI scoring tomorrow's risk from `outputs/islamabad_aqi_pipeline.joblib` |
| [app_dual_pipeline_streamlit.py](app_dual_pipeline_streamlit.py) | Live interactive Streamlit demo running BOTH pipelines (`pandas` & `DuckDB SQL` → `scikit-learn`) + threshold slider + `.joblib` forecast |
| [app_preview_streamlit.py](app_preview_streamlit.py) | Compact 55-line Streamlit preview snippet referenced on Slide 57 (Week 14 teaser) |
| [outputs/islamabad_aqi_pipeline.joblib](outputs/islamabad_aqi_pipeline.joblib) | Serialized complete `Pipeline` (`ColumnTransformer` + `RandomForestClassifier` + frozen `t* = 0.22`) |

## Quick Commands

```bash
# 1. Test the saved pipeline CLI right now (no extra packages needed):
/home/qureshi/ds/bin/python "Lecture 8/predict_cli.py" --pm25 42.5 --lag1 38.0 --temp 14.2 --season winter

# 2. Full clean rebuild from raw Lecture 3 sources:
/home/qureshi/ds/bin/python "Lecture 8/build_teaching_data.py"
/home/qureshi/ds/bin/python "Lecture 8/build_lecture_8_notebook.py"
/home/qureshi/ds/bin/python "Lecture 8/execute_lecture.py"
/home/qureshi/ds/bin/python "Lecture 8/export_v3_assets.py"
node "Lecture 8/build_slides_v3.mjs"
/home/qureshi/ds/bin/python "Lecture 8/validate_lecture_8.py"

# 3. Optional Week 14 Streamlit preview (once streamlit is installed):
streamlit run "Lecture 8/app_preview_streamlit.py"
```

## Scope & Caveats
- Single urban Pak-EPA monitor; not a city-wide exposure surface.
- Weather is measured at Islamabad Airport (Meteostat 41571), a separate location.
- 2024 has 181 winter-heavy monitor days; 2026 ends on 31 August.
- Significant 2025–2026 spring/monsoon regime shift observed — requires ongoing drift monitoring and periodic retraining before operational public-health use.
