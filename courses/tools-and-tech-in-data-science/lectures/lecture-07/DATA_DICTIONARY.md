# Lecture 7 — Northline asset-day extract: data dictionary

**Synthetic teaching fixture. No real utility, customer or personal data are used.**
The SQL case in Lecture 6 was Northline Water Utility. This is a second, asset-day extract from
the same fictional utility, built to teach exploratory data analysis rather than prediction.

## Files

| File | Rows | Grain |
|---|---:|---|
| `data/sites.csv` | 6 | one row per site |
| `data/assets.csv` | 48 | one row per asset |
| `data/sensor_limits.csv` | 4 | one valid range per measurement |
| `data/asset_days.csv` | 17,526 | one row per asset-day, including six duplicate copies |
| `data/build_manifest.json` | — | SHA-256 hashes, counts and quality notes |

After removing the six accidental copies, the analysis frame has **17,520 asset-days**:
48 assets × 365 days, 2025-10-01 to 2026-09-30.

## Keys and grain

- **Asset-day key:** `(asset_id, observed_on)`. It is unique after deduplication.
- **Row key:** `row_id` is unique by construction. It is not the analytical key.
- `asset_id` has the form `P{site}{asset}`. `site_id` is a foreign key to `sites.csv`.
- One asset appears once per day whether or not its telemetry arrived.

## Columns

| Column | Meaning | Notes |
|---|---|---|
| `row_id` | export row identifier | unique, but not an observation key |
| `source_row` | original export order | audit only |
| `asset_id` | pump asset | 48 assets |
| `site_id`, `site_name`, `region` | site attributes | six sites |
| `asset_type` | raw water, booster or transfer pump | three types |
| `commissioned_year`, `asset_age_years` | asset age | age in 2026 |
| `rated_flow_lps` | nominal rating | descriptive only |
| `observed_on` | calendar date | daily grain |
| `pressure_kpa` | mean daily pressure | absent when telemetry is offline |
| `flow_lps` | mean daily flow | absent when telemetry is offline |
| `vibration_mm_s` | mean daily vibration | 14 sentinels at 99.9 |
| `motor_temp_c` | mean daily motor temperature | 8 sentinels at -999 |
| `alarms_7d` | alarm count in the trailing window | integer, 0–7 |
| `days_since_service` | days since the last service visit | resets on the service schedule |
| `sensor_online` | telemetry arrived | false means measurements are NULL, not zero |
| `calibration_group` | A or B | B has the 2026-04-01 step |
| `failure` | a failure occurred **today** | 88 failure days |
| `failure_next_7d` | a failure occurs in the **next seven days** | 602 positive asset-days |
| `next_failure_code` | code of the next future failure | **post-outcome; never a model input** |
| `repair_hours_next_7d` | repair hours in the next seven days | **post-outcome; never a model input** |
| `repair_cost_usd` | cost of today's failure | null unless today is a failure day |

## Label definition

`failure_next_7d` is **strictly forward-looking**:

```
failure_next_7d(t) = 1 if any failure occurs on days t+1, ..., t+7
```

The build simulates seven hidden days beyond the exposed window, so every exposed asset-day has
a complete label. A failure day is not the same as a label-positive day: one failure creates up
to seven positive labels before it.

Do not treat `failure_next_7d` as a causal outcome or as an estimate of failure probability.
It is a teaching label.

## Leakage fields

`next_failure_code` and `repair_hours_next_7d` are recorded **after** the outcome. They are present
to make leakage visible in the audit. Both separate the label perfectly:

- `next_failure_code` present: 602 rows, 602 positives.
- `next_failure_code` absent: 16,918 rows, 0 positives.

Remove both before any model. A perfect univariate separator is a warning, not a discovery.

## Missingness and sentinels

- **Offline telemetry:** 614 asset-days. The row remains; the four measurements are NULL.
  Offline rows have a **higher** future failure rate (4.89% versus 3.38%), so a silent
  `dropna()` changes the denominator and biases the audit.
- **Vibration sentinel:** 99.9 mm/s on 14 rows. The valid limit is 12 mm/s; mask, do not
  treat as a genuine extreme.
- **Temperature sentinel:** -999 °C on 8 rows. The valid minimum is -20 °C; mask.
- **Repair cost missing:** 17,432 rows. This is structural: cost exists only on failure days.
  Do not impute a zero cost for non-failures when summarising repair cost per failure.

## Calibration step

From **2026-04-01**, every sensor in calibration group B adds:

- +0.90 mm/s to observed vibration
- +16 kPa to observed pressure

The underlying failure hazard is unchanged. The step is a measurement event, not a pump-health
event. Group A is the control group. The step is deliberately shared by half the fleet on one
date so a time plot can distinguish instrument drift from gradual wear.

## Duplicate copies

Six exact copies were appended with new `row_id` and `source_row` values, as a bad export would.
They are:

`P0101/2025-10-12`, `P0204/2025-11-17`, `P0302/2025-12-23`, `P0406/2026-01-29`,
`P0503/2026-04-20`, `P0608/2026-07-17`.

The policy is to remove the extra copy, not to average or keep both.

## Quality limits

| Quantity | Unit | Min valid | Max valid |
|---|---:|---:|---:|
| pressure | kPa | 0 | 800 |
| flow | L/s | 0 | 40 |
| vibration | mm/s | 0 | 12 |
| motor temperature | °C | -20 | 110 |

## Limits of the fixture

- Synthetic, deterministic and small: 88 failure events.
- Not a reliability estimate, maintenance study or cost model.
- Site differences, pressure associations and vibration thresholds are teaching examples.
- No causal effect of pressure, maintenance, calibration or site is identified.
- The data are designed so that a careless analysis produces a confident but wrong answer.
