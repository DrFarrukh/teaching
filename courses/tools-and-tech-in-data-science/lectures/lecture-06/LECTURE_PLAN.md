# CS-808 Lecture 6 — Analytical SQL

**Week 6, after OHT 1 · about 95 minutes · instructor-led**

This is the post-OHT block. OHT 1 (60 minutes) and the break are outside this lesson.
The lesson does not re-teach Weeks 1–5; it applies their grain, key and policy language
to a multi-table investigation.

## Central question

**When should data remain in related tables rather than being forced into one DataFrame?**

## Outcomes

Students should be able to:

- name the observation unit and key of each relation;
- distinguish a table primary key from an analytical key;
- check foreign keys with anti-joins;
- state join cardinality before executing a join;
- explain why an identifier-only join to a history table multiplies observations;
- write a temporal join on a deployment interval and an event window;
- choose `INNER`, `LEFT`, anti-join, `UNION`, `EXCEPT` and `INTERSECT` deliberately;
- use CTEs, subqueries and window functions at the correct grain;
- reconcile SQL results with pandas and save an auditable query log.

## Teaching sequence

| Minutes | Slides | Notebook cells | Block |
|---:|---|---|---|
| 0–5 | 1–2 | 1–2 | Framing after OHT 1; contract |
| 5–12 | 3–4 | 6 | Seven tables and declared grain |
| 12–22 | 5–7 | 7–10 | Primary vs analytical key; foreign keys; cardinality |
| 22–32 | 8–10 | 12–14 | Selection, `CASE`, absent rows vs NULLs |
| 32–45 | 11–15 | 16–17, 19, 21–22 | Temporal joins, event windows, coverage |
| 45–55 | 16–18 | 19, 24–25 | Clean cohort, aggregation, `HAVING` |
| 55–63 | 19–21 | 27–28 | Set operations, CTEs, subqueries |
| 63–70 | 22–23 | 30–31 | `ROW_NUMBER`, `LAG`, window frames |
| 70–82 | 24–28 | 33–36 | SQL↔pandas, Parquet, accounting, query log |
| 82–90 | 29–30 | — | Assignment 2 bridge and exit check |
| 90–95 | — | — | Buffer and questions |

Pacing is an instructor estimate; the lesson has not been classroom-piloted.

## Live build

Connect to the read-only DuckDB database and build an auditable analysis-ready cohort:

`readings → active deployment → asset → site`

Then:

1. reconcile every raw row to a disposition;
2. join event windows without multiplying observations;
3. aggregate pressure readings at site grain;
4. compare the SQL result with a pandas groupby;
5. write Parquet and a query log.

## Inputs and outputs

**Inputs:** seven synthetic CSVs and one DuckDB database, all hash-checked against
`data/build_manifest.json`. No network access.

**Outputs:** clean cohort CSV and Parquet, site-day summary, query log (CSV and JSON),
run record, 30-slide deck, executed notebook and 18 slide assets.

## Expected numerical results

- 1,932 raw readings = 1,904 clean + 6 copies + 14 suspect + 8 invalid.
- 1,980 potential sensor-days = 1,926 present + 54 absent.
- Sensor-only deployment join: 2,268 rows; correct temporal join: 1,932 rows (+336).
- Event label-only join: 9,118 rows; event-window join: 306 rows.
- Current-deployment inner join: 1,865 rows; left join: 1,904; anti-join: 39.
- Site pressure readings: S01 261 / S02 175 / S03 173 / S04 262.

## Scope boundary

OHT 1 is separate. This lesson does not cover ML preprocessing, Polars benchmarking, streaming
or dashboard delivery. Advanced SQL practice reduced in Week 6 continues in Week 8. Assignment 2
uses the same validated-cohort and query-log standard on a different dataset.

## Teaching files

- `PPTX_RUN_SHEET.md`: 95-minute slide and notebook run sheet.
- `lecture_6_v3.ipynb`: executed notebook with saved outputs.
- `SQL_REFERENCE.md`: printable operation and check reference.
- `DATA_DICTIONARY.md`: fields, grain, keys, policies and limitations.
- `INSTRUCTOR_NOTES.md`: board plan, expected answers and common errors.
