# Lecture 6 data dictionary — Northline Water Utility

## Provenance

| Field | Value |
|---|---|
| Dataset | Northline Water Utility pump telemetry |
| Status | **Synthetic teaching fixture** |
| Generator | `build_teaching_data.py` |
| Seed | 8086 |
| Study window | 2026-07-01 to 2026-09-28 (90 days) |
| Database | `data/northline.duckdb` (read-only in class) |
| Source files | Seven CSVs in `data/` |
| Manifest | `data/build_manifest.json` with SHA-256 for every file |
| Network | None |

The fixture is shaped to teach relational grain, key checks, join cardinality, temporal
joins, event windows, set operations, CTEs, window functions and SQL/pandas reconciliation.
It is **not** a real utility, customer or personal dataset. No result should be read as an
operational or causal claim about a real water system.

## Tables

### `sites` — 4 rows

| Column | Type | Meaning |
|---|---|---|
| `site_id` | text, PK | `S01`–`S04` |
| `site_name` | text | Riverside, Hillcrest, Eastfield, Southbank |
| `region` | text | North, Central, South |
| `commissioned_year` | integer | Site commissioning year |

**Grain:** one row per site.

### `assets` — 10 rows

| Column | Type | Meaning |
|---|---|---|
| `asset_id` | text, PK | `P01`–`P10` |
| `site_id` | text, FK → `sites` | Owning site |
| `asset_type` | text | raw-water, booster or transfer pump |
| `model` | text | Synthetic model code |
| `commissioned_on` | date | Asset commissioning date |
| `status` | text | `in_service` or `commissioning` |

**Grain:** one row per pump asset.

### `sensors` — 22 rows

| Column | Type | Meaning |
|---|---|---|
| `sensor_id` | text, PK | `PS01`–`PS10`, `FS01`–`FS10`, `VS01`, `VS02` |
| `serial_no` | text | Synthetic serial number |
| `quantity` | text | `pressure_kpa`, `flow_lps` or `vibration_mm_s` |
| `unit` | text | `kPa`, `L/s` or `mm/s` |
| `manufacturer` | text | Synthetic manufacturer |
| `commissioned_on` | date | Sensor commissioning date |

**Grain:** one row per physical sensor. A sensor is not permanently attached to an asset;
the relationship is in `deployments`.

### `deployments` — 26 rows

| Column | Type | Meaning |
|---|---|---|
| `deployment_id` | text, PK | `D001`–`D026` |
| `sensor_id` | text, FK → `sensors` | Deployed sensor |
| `asset_id` | text, FK → `assets` | Asset during the interval |
| `installed_on` | date | First day of the interval (inclusive) |
| `removed_on` | date or NULL | First day **after** the interval; NULL = current |

**Grain:** one row per sensor deployment interval.

**Temporal convention:** `installed_on <= observed_on < removed_on`. The removal day belongs
to the next deployment. This half-open convention is part of the join key.

`VS01` and `VS02` are portable vibration sensors with three intervals each; this is the
source of the deliberately dangerous identifier-only join.

### `readings` — 1,932 rows

| Column | Type | Meaning |
|---|---|---|
| `reading_id` | text, PK | `R00001`–`R01932` |
| `source_row` | integer | Source row order |
| `sensor_id` | text, FK → `sensors` | Reporting sensor |
| `observed_on` | date | Observation day |
| `value` | double | Measurement in the sensor's unit |
| `quality_flag` | text | `ok`, `suspect` or `invalid` |

**Grain:** intended as one row per sensor-day, but the analytical key
`(sensor_id, observed_on)` is **not unique** until the six confirmed copies are removed.

**Quality accounting:**

| Disposition | Rows |
|---|---:|
| Raw rows | 1,932 |
| Clean cohort | 1,904 |
| Duplicate copies | 6 |
| Suspect rows | 14 |
| Invalid rows | 8 |

**Absent sensor-days:** 1,980 potential − 1,926 present unique = **54**. Missingness is
encoded by absent rows, not by NULL values in `value` (there are zero NULL values).

**Confirmed duplicate keys:** FS03 2026-08-11; FS09 2026-09-18; PS01 2026-07-20;
PS07 2026-09-02; VS01 2026-07-23; VS02 2026-09-09. The source QA note confirms these are
accidental copies; remove only the extra row and log the decision.

**Invalid rows:** eight values violate engineering limits (negative pressure, flow 999,
vibration 150, etc.). They remain in the raw table for audit and are excluded from the clean
cohort. **Suspect rows:** fourteen values are within limits but source-flagged for review;
they are also excluded from the validated cohort and reported separately.

### `events` — 48 rows

| Column | Type | Meaning |
|---|---|---|
| `event_id` | text, PK | `E001`–`E048` |
| `asset_id` | text, FK → `assets` | Asset affected |
| `event_type` | text | inspection, maintenance, calibration or failure |
| `started_on` | date | First day of the event |
| `ended_on` | date | Last day of the event |
| `severity` | text | low, medium or high |
| `team` | text | A, B or C |

**Grain:** one row per event.

**Temporal convention:** `started_on <= observed_on <= ended_on` (inclusive). Events for one
asset do not overlap in this fixture. Joining readings to events on `asset_id` alone matches
all events for that asset and inflates the row count; the date containment is part of the
correct join.

### `sensor_limits` — 3 rows

| Quantity | Unit | Min valid | Max valid |
|---|---|---:|---:|
| `pressure_kpa` | kPa | 0 | 1,200 |
| `flow_lps` | L/s | 0 | 60 |
| `vibration_mm_s` | mm/s | 0 | 20 |

**Grain:** one valid range per measurement quantity.

## Clean-cohort policy

A reading enters `clean_readings` when all of the following hold:

1. `quality_flag = 'ok'`;
2. it is the first row for its `(sensor_id, observed_on)` key ordered by `reading_id`
   (the other five copies are removed);
3. an active deployment exists for the sensor on the observation date;
4. the value lies within the engineering limits for its quantity.

The clean cohort attaches `asset_id`, `quantity`, `unit` and `serial_no` to each reading.
It does not alter the source files.

## Known limitations

- Synthetic values and event dates; no real operational interpretation is valid.
- The fixture has 22 sensors and 90 days; performance on larger data is not tested here.
- Event windows are non-overlapping per asset, so the event-window join returns at most one
  event per reading. A production design must state what to do when windows overlap.
- The clean policy is deliberately conservative; other defensible policies exist.
- The database is read-only in class, so teaching defects live only in the fixture or in
  temporary views, never in the source.
