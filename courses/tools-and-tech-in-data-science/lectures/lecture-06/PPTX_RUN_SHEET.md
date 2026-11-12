# Lecture 6 — Analytical SQL: slide-led run sheet

Use [outputs/CS808_Lecture_06_Analytical_SQL_V3.pptx](outputs/CS808_Lecture_06_Analytical_SQL_V3.pptx).
The deck has **30 slides** and **18 registered notebook assets**. The notebook has **37 cells,
including 25 code cells**, with saved outputs.

- Deck: `outputs/CS808_Lecture_06_Analytical_SQL_V3.pptx`
- Notebook: `lecture_6_v3.ipynb`
- Database: `data/northline.duckdb` (read-only)
- Build manifest: `data/build_manifest.json`
- Query log: `outputs/v3/query_log.json`
- Slide alignment: `outputs/v3/slide_alignment.json`

Cell numbers below count every visible cell from 1, including Markdown. Run notebook code in
order; keep it open while returning to the slides. Timings include demonstrations and discussion.

## 95-minute delivery (after OHT 1 and the break)

| Minutes | Slides | Notebook cells | Slide → notebook switch |
|---:|---|---|---|
| 0–5 | 1–2 | 1–2 | Frame the post-OHT block; do not re-teach the paper |
| 5–12 | 3–4 | 6 | **Slide 3:** show the seven tables; **slide 4:** state grain before querying |
| 12–22 | 5–7 | 7–10 | **Slide 5:** run cell 7; **slide 6:** cell 8; **slide 7:** cells 9–10 |
| 22–32 | 8–10 | 12–14 | **Slide 8:** cell 12; **slide 9:** cell 13; **slide 10:** cell 14 |
| 32–45 | 11–15 | 16–17, 19, 21–22 | **Slide 11:** cell 16; **slide 12:** cell 17; **slide 13:** cell 19; **slide 14:** cell 21; **slide 15:** cell 22 |
| 45–55 | 16–18 | 19, 24–25 | **Slide 16:** explain the clean-cohort CTE; **slide 17:** cell 24; **slide 18:** cell 25 |
| 55–63 | 19–21 | 27–28 | **Slide 19:** cell 27; **slide 20:** trace the CTE grain; **slide 21:** cell 28 |
| 63–70 | 22–23 | 30–31 | **Slide 22:** cell 30; **slide 23:** cell 31 |
| 70–82 | 24–28 | 33–36 | **Slide 24:** cell 33; **slide 25:** cell 34; **slide 26:** cell 35; **slide 27:** accounting; **slide 28:** cell 36 |
| 82–90 | 29–30 | — | Assignment 2 bridge and exit check |
| 90–95 | — | — | Buffer and questions |

**Optional if time is short:** slides 8, 18, 20, 25 and 26 can be compressed. Do not omit the
sensor-only join (slide 12), the temporal condition (slide 13), the event window (slide 14),
coverage (slide 15), the clean cohort (slide 16) or the accounting (slide 27).

## Board checks

- **Primary vs analytical key:** `reading_id` is unique; `(sensor_id, observed_on)` has six
  duplicate groups. A unique row id does not guarantee a unique observation.
- **Cardinality:** VS01 and VS02 each have three deployment intervals. Joining on `sensor_id`
  alone matches all three; the interval condition selects the active one.
- **Row explosion:** 1,932 → 2,268 is +336 duplicated observations, not +336 new evidence.
- **Event windows:** 9,118 asset-only rows collapse to 306 readings inside an event.
- **Coverage:** current-deployment inner join 1,865; left join 1,904; anti-join 39.
- **Accounting:** 1,932 = 1,904 + 6 + 14 + 8; separately 1,980 = 1,926 + 54.
- **Site grain:** S01 261, S02 175, S03 173, S04 262 pressure readings. `COUNT(*)` is readings,
  not sites or sensors.

## Expected results

| Check | Expected |
|---|---:|
| Raw readings | 1,932 |
| Present unique sensor-days | 1,926 |
| Absent sensor-days | 54 |
| Clean cohort | 1,904 |
| Duplicate copies | 6 |
| Suspect rows | 14 |
| Invalid rows | 8 |
| Sensor-only deployment join | 2,268 |
| Correct temporal join | 1,932 |
| Event label-only join | 9,118 |
| Event-window join | 306 |
| Current-deployment inner join | 1,865 |
| Current-deployment left join | 1,904 |
| Current-deployment anti-join | 39 |
| Logged queries | 22 |
| Site pressure means (kPa) | S01 380.00 · S02 380.17 · S03 372.36 · S04 385.23 |

These are fixture-specific results, not live constants. The utility is synthetic.

## Rebuild

From the course root:

```bash
python "Lecture 6/build_teaching_data.py"
python "Lecture 6/build_lecture_6_notebook_v3.py"
python "Lecture 6/execute_lecture.py"
python "Lecture 6/export_v3_assets.py"
node "Lecture 6/build_slides_v3.mjs"
python validate_v3_teaching_package.py
```

The deck builder checks the notebook SHA-256 recorded in
`outputs/v3_figures/asset_manifest.json` and rejects stale assets.

## Claims and limits

- The dataset is synthetic; no real utility, customer or personal data are used.
- Deployment intervals are half-open; event windows are inclusive. The difference is intentional.
- Event-window rows describe **what happened during** an event, not what the event caused.
- The lesson does not estimate a maintenance effect, a causal pass-through or a failure probability.
- OHT 1 is separate and is not reproduced in this deck.
- Pacing and PowerPoint rendering were reviewed locally; classroom timing has not been piloted.
