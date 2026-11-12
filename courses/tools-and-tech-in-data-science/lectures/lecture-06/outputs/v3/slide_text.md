# CS-808 Lecture 6 V3 - slide text

Extracted from the final PPTX for search and accessibility. Speaker notes remain in the deck.

## Slide 1

Analytical SQL: data belongs in related tables
AFTER OHT 1
Seven related tables.
One validated cohort.
No silent row multiplication.
1
Name the
grain
→
2
Check the
key
→
3
Validate
cardinality
→
4
Report the
coverage
1

## Slide 2

After OHT 1: the second half of Week 6
AFTER OHT 1
OHT 1 complete
Weeks 1–5

Paper already written.

No re-teach here.
SQL block
About 95 minutes

Seven tables
One DuckDB file
One clean cohort
Assignment 2
Validated cohort
Query log
Row accounting
Short interpretation
The synthetic utility is a teaching fixture; the relational reasoning and SQL are real.
2

## Slide 3

One system, seven tables
RELATIONAL MODEL
Synthetic fixture · seven tables · 90 daily observations · 1,932 raw readings
3

## Slide 4

Grain is a promise
RELATIONS AND GRAIN
State the grain before any query; a join is valid only if both sides have a known grain.
4

## Slide 5

Primary key is not the analytical key
RELATIONS AND GRAIN
Eight key checks · only the analytical key fails: six sensor-days appear twice.
5

## Slide 6

Foreign keys: check with an anti-join
RELATIONS AND GRAIN
Five anti-joins · zero orphans is a check result, not an assumption.
6

## Slide 7

Cardinality is a property of the relationship
CARDINALITY
A portable sensor moves through three assets; sensor_id alone is not an active deployment.
7

## Slide 8

Projection, selection, order
QUERY SHAPE
SELECT reading_id, sensor_id,
       observed_on, value
FROM readings
WHERE sensor_id = 'PS02'
  AND observed_on BETWEEN
      DATE '2026-09-01' AND DATE '2026-09-07'
ORDER BY observed_on;
What the query keeps
Projection: columns.

Selection: rows.

ORDER BY is presentation
unless order is the question.

7 rows returned.
Notebook cell 12 · a raw week for one pressure sensor.
8

## Slide 9

CASE makes the policy visible
QUALITY POLICY
CASE makes the exclusion decision explicit: 8 invalid → exclude; 14 suspect → review.
9

## Slide 10

Absent rows are not NULLs
QUALITY POLICY
1,932 present rows, 0 NULL values; 54 sensor-days are absent entirely.
10

## Slide 11

Joins follow keys - and time
JOINS AND CARDINALITY
Temporal join: reading → active deployment → asset → site. The reading grain is preserved.
11

## Slide 12

The dangerous join: sensor_id only
JOINS AND CARDINALITY
Sensor-only join: 1,932 → 2,268 rows. The extra 336 are duplicated observations.
12

## Slide 13

The temporal join closes the trap
JOINS AND CARDINALITY
JOIN deployments d
  ON r.sensor_id = d.sensor_id
 AND r.observed_on >= d.installed_on
 AND (d.removed_on IS NULL
      OR r.observed_on < d.removed_on)
The interval condition
1,932 rows.

One active interval
per sensor-day.

removed_on is exclusive.
Notebook cells 17 and 19 · the window is part of the join key.
13

## Slide 14

Events are windows, not labels
JOINS AND CARDINALITY
Asset-only join: 9,118 rows. Event-window join: 306 readings actually inside an event.
14

## Slide 15

Coverage: inner, left, anti
JOINS AND CARDINALITY
Current-deployment inner join loses 39 historical readings; left join retains them; anti-join reports them.
15

## Slide 16

Make the clean cohort explicit
CLEANING POLICY
WITH dedup AS (
  SELECT r.*, row_number() OVER (
    PARTITION BY sensor_id, observed_on
    ORDER BY reading_id) AS rn
  FROM readings r
  WHERE quality_flag = 'ok'
)
SELECT d.*, dep.asset_id
FROM dedup d
JOIN deployments dep ON ...
WHERE d.rn = 1 AND value BETWEEN ...;
The clean cohort
1,904 clean rows.

6 copies removed.
14 suspect + 8 invalid
excluded.

Policy is visible.
Notebook cell 19 · deduplicate first, then attach the active deployment and engineering limits.
16

## Slide 17

Aggregate at the grain of the question
AGGREGATION
COUNT(*) is readings, not sites or sensors; S04 has more rows because it has more deployed sensors.
17

## Slide 18

WHERE filters rows; HAVING filters groups
AGGREGATION
SELECT a.site_id, count(*) AS readings
FROM clean_readings r
JOIN assets a USING (asset_id)
WHERE r.quantity = 'pressure_kpa'
GROUP BY 1
HAVING count(*) > 180
ORDER BY readings DESC;
Filter before or after?
S04: 262 readings
S01: 261 readings

WHERE filters rows.
HAVING filters groups.

Two different stages.
Notebook cell 25 · HAVING is evaluated on the grouped result.
18

## Slide 19

Set operations compare whole rows
SET OPERATIONS AND CTES
UNION removes duplicates; UNION ALL preserves them; EXCEPT and INTERSECT compare whole rows.
19

## Slide 20

Name each grain before the next join
SET OPERATIONS AND CTES
1
Raw
readings
→
2
Dedup +
policy
→
3
Active
deployment
→
4
Validated
cohort
reading → sensor-day → asset-day → site-day
Each stage states its key; each join states its cardinality.
The notebook uses the same pipeline for the cohort, the site summary and the query log.
20

## Slide 21

Subqueries answer coverage questions
SET OPERATIONS AND CTES
Correlated subquery and EXISTS expose latest raw date and invalid flags without collapsing the sensor grain.
21

## Slide 22

Window functions keep the row grain
WINDOW FUNCTIONS
ROW_NUMBER picks one latest row per sensor; 22 sensors remain 22 rows.
22

## Slide 23

LAG and frames compare within a partition
WINDOW FUNCTIONS
LAG and a 7-row frame compare within PS02; shaded bands are P02 event windows.
23

## Slide 24

SQL and pandas must agree
RECONCILIATION
pd_site = (clean_df
  .query("quantity == 'pressure_kpa'")
  .groupby(['site_id', 'site_name'])
  .agg(readings=('value', 'size'),
       sensors=('sensor_id', 'nunique'),
       mean=('value', 'mean'))
  .reset_index())

assert_frame_equal(site_summary, pd_site)
SQL == pandas
4 rows.

Same counts.
Same means.

Independent check.
Notebook cell 33 · the comparison is an assertion, not a visual inspection.
24

## Slide 25

Register a DataFrame; parameterise the query
RECONCILIATION
con.register('alert_thresholds', thresholds)

alerts = con.execute("""
SELECT quantity, count(*) AS n
FROM clean_readings r
JOIN alert_thresholds t USING (quantity)
WHERE r.value > t.alert_high
GROUP BY 1
""").df()
Register, then query
flow_lps: 337
pressure_kpa: 317
vibration_mm_s: 3

Policy thresholds,
not measurement errors.
Notebook cell 34 · the registered frame is a view, not a copy into the database.
25

## Slide 26

Write Parquet, then read it back
RECONCILIATION
COPY (SELECT * FROM clean_readings)
TO 'clean_readings.parquet'
   (FORMAT PARQUET);

SELECT count(*)
FROM read_parquet('clean_readings.parquet');
Round-trip
1,904 rows out.

1,904 rows back.

The file is portable;
the query is repeatable.
Notebook cell 35 · Parquet is the hand-off to the Week 7 benchmarking lesson.
26

## Slide 27

Reconcile every row
RECONCILIATION
Every raw row has a disposition; the accounting sum is an assertion.
27

## Slide 28

Save the query log, not just the CSV
REPRODUCIBILITY
22 named queries; each saves SQL text, row count and a result hash.
28

## Slide 29

Assignment 2: the same logic, a different dataset
ASSIGNMENT 2 BRIDGE
Week 7 reuses the Northline database for the pandas / Polars / DuckDB benchmark.
29

## Slide 30

Exit check: defend the query, not just run it
EXIT CHECK
1
Name the
grain
→
2
State the
key
→
3
Validate the
cardinality
→
4
Report the
coverage
A query that runs is not yet a query that means what you claim.
30

