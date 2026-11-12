# Lecture 6 · Analytical SQL: when data belongs in related tables

**Week 6, after OHT 1 · about 95 minutes**

This is the focused SQL block that follows OHT 1. The paper and break are outside this lesson. The case is **Northline Water Utility**, an explicitly **synthetic** pump-telemetry system: four sites, ten assets, twenty-two sensors, deployment history, daily readings and maintenance events. The SQL is real; the utility is not.

> **Central question:** when should data stay in related tables instead of being forced into one DataFrame?

## Start here

| File | Use |
|---|---|
| [PowerPoint slides](outputs/CS808_Lecture_06_Analytical_SQL_V3.pptx) · [PDF](outputs/CS808_Lecture_06_Analytical_SQL_V3.pdf) | 30-slide teaching deck with speaker notes |
| [Executed notebook](lecture_6_v3.ipynb) · [Open in Colab](https://colab.research.google.com/github/DrFarrukh/teaching/blob/main/courses/tools-and-tech-in-data-science/lectures/lecture-06/lecture_6_v3.ipynb) | 37 cells, 25 code, saved outputs |
| [PPTX run sheet](PPTX_RUN_SHEET.md) | 95-minute timing, slide-to-cell switches and expected results |
| [Lecture plan](LECTURE_PLAN.md) | Outcomes, sequence and scope |
| [Data dictionary](DATA_DICTIONARY.md) | Tables, grain, keys, quality policy and limits |
| [SQL reference](SQL_REFERENCE.md) | Printable relational-algebra and SQL reference |

For local use, install `requirements.txt`, launch Jupyter from this folder, and run the notebook cells in order. The notebook needs `duckdb`, `pandas`, `matplotlib`, `nbformat` and `nbclient`. It uses no network; the DuckDB file is opened read-only and every input is hash-checked against `data/build_manifest.json`.

## Verified results

| Result | Value |
|---|---:|
| Tables | 7 |
| Raw readings | 1,932 |
| Unique present sensor-days | 1,926 |
| Absent sensor-days | 54 |
| Clean cohort | 1,904 |
| Duplicate copies removed | 6 |
| Suspect rows excluded | 14 |
| Invalid rows excluded | 8 |
| Sensor-only join | 2,268 rows |
| Correct temporal join | 1,932 rows |
| Join explosion | +336 rows |
| Event label-only join | 9,118 rows |
| Event-window join | 306 rows |
| Current-deployment inner join | 1,865 rows |
| Current-deployment anti-join | 39 rows |
| Logged queries | 22 |

**Accounting assertion:** \(1{,}932 = 1{,}904\) clean \(+ 6\) copies \(+ 14\) suspect \(+ 8\) invalid. Separately, \(1{,}980\) potential sensor-days \(= 1{,}926\) present \(+ 54\) absent.

## Package contents

| Path | Purpose |
|---|---|
| `data/` | Synthetic CSVs, DuckDB database and build manifest |
| `outputs/v3/` | Cohort, Parquet, site-day summary, query log, run record and previews |
| `outputs/v3_figures/` | Slide assets and manifests |
| `lecture_6_v3.ipynb` | Executed teaching notebook with saved outputs |
| `outputs/CS808_Lecture_06_Analytical_SQL_V3.pptx` | Teaching deck |
| `outputs/CS808_Lecture_06_Analytical_SQL_V3.pdf` | PDF backup |

## Scope and limits

- The fixture is **synthetic**. It is not a real utility, customer or personal dataset.
- Event windows are **inclusive** (`started_on <= observed_on <= ended_on`). Deployment intervals are **half-open** (`installed_on <= observed_on < removed_on`). These conventions are deliberately different and are stated in the data dictionary.
- The lesson teaches alignment and coverage, not causal effects of maintenance on pressure.
- Advanced SQL practice displaced by the shorter Week 6 block continues in Week 8.
- Assignment 2 uses the same evidence standard on a different dataset.
- Week 7 reuses this database for the pandas / Polars / DuckDB benchmark.
