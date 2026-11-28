# Data Contract — `<Your Project Title>`

Replace every placeholder below with your team's real dataset specification.

## 1. Provenance & License
- **Source(s):** *(Exact URL / agency / dataset name)*
- **License / Usage Terms:** *(Public domain / CC-BY / MIT / Kaggle license)*
- **Collection Period & Coverage:** *(Start date – end date; geographic or entity coverage)*

## 2. Table Grain & Keys
- **Primary Grain:** *(e.g., 1 row = 1 calendar date per station)*
- **Primary Key:** *(e.g., `date` or `(station_id, date)` — must be 100% unique after `src/prepare.py`)*
- **Join Strategy:** *(List any multi-table joins and validation mode, e.g., `validate="one_to_one"` or `LEFT JOIN` anti-join audit)*

## 3. Schema, Ranges & Missingness Policy

| Column | Dtype | Role | Valid Range / Allowed Values | Missing Policy |
|---|---|---|---|---|
| `date` | `datetime64[ns]` | Time key | `2024-01-01` to `2026-12-31` | Not nullable |
| `region` | `string` | Categorical feature | `{"north", "south", "central"}` | Imputed inside `Pipeline` (`most_frequent`) |
| `sensor_value` | `float64` | Numeric feature | `[0.0, 500.0]` | Keep as `NaN` + `sensor_missing` flag; never zero-fill |
| `temp_c` | `float64` | Numeric feature | `[-20.0, 55.0]` | Median imputed on train split only |
| `target_alert` | `int64` | Binary target | `{0, 1}` | Rows with missing target excluded & logged |

## 4. Known Data Quality Issues
1. *(e.g., Sentinel values like `-999` or `0` converted to `NaN` before modeling.)*
2. *(e.g., Coverage drop during monsoon / weekend holidays documented in Tab 1.)*
