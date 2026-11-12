# Lecture 6 SQL reference

A printable companion to the notebook. Examples use the Northline tables.

## 1. Relational algebra → SQL

| Idea | SQL shape | Northline example |
|---|---|---|
| Relation | table or view | `readings` |
| Selection (rows) | `WHERE` | pressure readings on one date |
| Projection (columns) | `SELECT` list | `sensor_id, observed_on, value` |
| Rename | `AS` | `count(*) AS readings` |
| Join | `JOIN ... ON ...` | readings ⋈ active deployment |
| Group | `GROUP BY` | one row per site × quantity |
| Keep groups | `HAVING` | sites with more than 180 readings |
| Union | `UNION` / `UNION ALL` | event types; append audit rows |
| Difference | `EXCEPT` | sensors with no invalid reading |
| Intersection | `INTERSECT` | assets with both failure and maintenance |

Logical order: `FROM` → `WHERE` → `GROUP BY` → `HAVING` → window functions → `SELECT`
→ `ORDER BY` → `LIMIT`.

## 2. Keys and grain

```sql
-- Primary key check: one row per reading_id
SELECT count(*) - count(DISTINCT reading_id) AS duplicate_rows
FROM readings;

-- Analytical key check: sensor-day should be unique after cleaning
SELECT sensor_id, observed_on, count(*) AS n
FROM readings
GROUP BY 1, 2
HAVING count(*) > 1;
```

A primary key protects the table's own row identity. An analytical key protects the
observation unit you intend to analyse. They are not the same claim.

## 3. Foreign keys as anti-joins

```sql
SELECT count(*) AS orphans
FROM readings r
LEFT JOIN sensors s ON s.sensor_id = r.sensor_id
WHERE s.sensor_id IS NULL;
```

Use one anti-join per relationship. Zero orphans is a result to report, not an assumption.

## 4. Join cardinality

State the expected relationship **before** executing:

| Relationship | Right-side rule | Check |
|---|---|---|
| one-to-one | one row per key on both sides | `count(*)` preserved |
| many-to-one | at most one row per left key | right key unique |
| one-to-many | left row repeats | expected multiplication |
| many-to-many | both sides repeat | usually a modelling error |

```sql
-- Diagnostic: right-side key must be unique for a preserving many-to-one join
SELECT sensor_id, count(*) AS n
FROM deployments
GROUP BY 1
HAVING count(*) > 1;
```

## 5. Temporal deployment join

```sql
SELECT r.reading_id, r.sensor_id, r.observed_on, r.value, d.asset_id
FROM readings r
JOIN deployments d
  ON r.sensor_id = d.sensor_id
 AND r.observed_on >= d.installed_on
 AND (d.removed_on IS NULL OR r.observed_on < d.removed_on);
```

`removed_on` is **exclusive**. The removal day belongs to the next deployment. Joining on
`sensor_id` alone matches every historical interval and multiplies rows.

## 6. Event-window join

```sql
SELECT r.reading_id, e.event_id, e.event_type
FROM clean_readings r
JOIN events e
  ON e.asset_id = r.asset_id
 AND r.observed_on BETWEEN e.started_on AND e.ended_on;
```

Event windows are **inclusive**. This query answers “which readings fell inside an event?”,
not “what did the event cause?”. If event windows can overlap, decide whether to aggregate
events or select a primary event; never let the join silently choose.

## 7. Coverage: inner, left, anti

```sql
-- Inner: only matched rows
SELECT count(*)
FROM clean_readings r
JOIN deployments d
  ON d.sensor_id = r.sensor_id
 AND d.removed_on IS NULL
 AND r.observed_on >= d.installed_on;

-- Left: keep all left rows
SELECT count(*)
FROM clean_readings r
LEFT JOIN deployments d
  ON d.sensor_id = r.sensor_id
 AND d.removed_on IS NULL
 AND r.observed_on >= d.installed_on;

-- Anti: only unmatched left rows
SELECT count(*)
FROM clean_readings r
WHERE NOT EXISTS (
    SELECT 1 FROM deployments d
    WHERE d.sensor_id = r.sensor_id
      AND d.removed_on IS NULL
      AND r.observed_on >= d.installed_on
);
```

An inner join silently changes the cohort. A left join retains it. An anti-join reports the
gap. Choose according to the question and state the choice.

## 8. Aggregation

```sql
SELECT a.site_id,
       count(*) AS readings,
       count(DISTINCT r.sensor_id) AS sensors,
       count(DISTINCT r.observed_on) AS days,
       round(avg(r.value), 2) AS mean_pressure_kpa
FROM clean_readings r
JOIN assets a ON a.asset_id = r.asset_id
WHERE r.quantity = 'pressure_kpa'
GROUP BY 1
HAVING count(*) > 180
ORDER BY readings DESC;
```

`COUNT(*)` counts rows. `COUNT(DISTINCT ...)` counts entities. `WHERE` filters rows before
grouping; `HAVING` filters groups after aggregation. `AVG` uses the rows that survive both.

## 9. Set operations

```sql
SELECT sensor_id FROM sensors
EXCEPT
SELECT sensor_id FROM readings WHERE quality_flag = 'invalid';

SELECT asset_id FROM events WHERE event_type = 'failure'
INTERSECT
SELECT asset_id FROM events WHERE event_type = 'maintenance';
```

- `UNION` removes duplicate rows.
- `UNION ALL` preserves duplicates and is usually faster.
- `EXCEPT` / `INTERSECT` compare whole rows; column order and types must align.

## 10. CTEs and subqueries

```sql
WITH dedup AS (
    SELECT r.*, row_number() OVER (
        PARTITION BY sensor_id, observed_on
        ORDER BY reading_id) AS rn
    FROM readings r
    WHERE quality_flag = 'ok'
)
SELECT d.*, dep.asset_id
FROM dedup d
JOIN deployments dep
  ON d.sensor_id = dep.sensor_id
 AND d.observed_on >= dep.installed_on
 AND (dep.removed_on IS NULL OR d.observed_on < dep.removed_on)
WHERE d.rn = 1;
```

```sql
-- Correlated scalar subquery
SELECT s.sensor_id,
       (SELECT max(r.observed_on) FROM readings r
        WHERE r.sensor_id = s.sensor_id) AS latest_raw
FROM sensors s;

-- EXISTS
SELECT s.sensor_id
FROM sensors s
WHERE EXISTS (
    SELECT 1 FROM readings r
    WHERE r.sensor_id = s.sensor_id AND r.quality_flag = 'invalid'
);
```

A CTE names an intermediate grain. A subquery answers a coverage or existence question
without materialising a misleading joined table.

## 11. Window functions

```sql
-- One latest row per sensor
SELECT sensor_id, observed_on, value
FROM (
    SELECT r.*, row_number() OVER (
        PARTITION BY sensor_id
        ORDER BY observed_on DESC, reading_id DESC) AS rn
    FROM clean_readings r
) ranked
WHERE rn = 1;

-- Previous day and 7-row trailing mean
SELECT observed_on, value,
       lag(value) OVER (ORDER BY observed_on) AS previous_value,
       avg(value) OVER (ORDER BY observed_on
           ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS rolling_7
FROM clean_readings
WHERE sensor_id = 'PS02'
ORDER BY observed_on;
```

- `ROW_NUMBER` returns one row per partition; ties need an explicit tie-breaker.
- `RANK` / `DENSE_RANK` preserve ties.
- `ROWS` counts physical rows; `RANGE` uses the ordering value.
- The output keeps the input row grain unless you add `GROUP BY`.

## 12. SQL ↔ pandas and DuckDB

```python
# Query result to pandas
df = con.execute(sql).df()

# pandas DataFrame as a queryable view
con.register('alert_thresholds', thresholds)
alerts = con.execute("""
    SELECT r.quantity, count(*) AS n
    FROM clean_readings r
    JOIN alert_thresholds t USING (quantity)
    WHERE r.value > t.alert_high
    GROUP BY 1
""").df()

# Parameter binding
con.execute("SELECT * FROM sites WHERE site_id = ?", ['S04']).df()

# Parquet round-trip
con.execute("COPY (SELECT * FROM clean_readings) TO 'clean.parquet' (FORMAT PARQUET)")
con.execute("SELECT count(*) FROM read_parquet('clean.parquet')").fetchone()
```

Compare the SQL result with an independent pandas groupby and use
`pandas.testing.assert_frame_equal`, not a visual check.

## 13. Query-review checklist

1. What is one row on each side?
2. What is the key on each side?
3. What cardinality does the join assume?
4. Does the right side have at most one row per left key?
5. Which rows are unmatched, and where are they reported?
6. Does the `WHERE` clause change the cohort before aggregation?
7. Is the denominator the one the question needs?
8. Were duplicate copies removed with evidence, not by `DISTINCT`?
9. Are absent rows kept absent rather than zero-filled?
10. Is the SQL text, row count and result hash saved with the output?
