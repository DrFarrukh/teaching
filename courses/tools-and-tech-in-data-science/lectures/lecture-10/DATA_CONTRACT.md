# Data Contract — Islamabad Daily AQI & Weather Pipeline

| Property | Specification |
|---|---|
| **Grain & Primary Key** | One row per calendar day (`date`, ISO `YYYY-MM-DD`, unique, strictly ascending). |
| **Raw Sources** | `data/epa_daily.csv` (EPA Islamabad daily station) + `data/meteostat_daily_weather.csv` (Islamabad airport station). |
| **Target** | `high_pm25_next_day` $\in \{0, 1\}$, defined as `pm25_ug_m3 >= 55.5` on date $t$, predicted strictly from features available at $t-1$. |
| **Missingness Policy** | Impossible/sentinel values quarantined to `NaN` (never zero-filled). Explicit `pm25_lag1_missing` flag retained; numeric imputation fit inside training fold only. |
| **Join Policy** | Explicit daily calendar spine (`pd.date_range`) left-joined with `validate="one_to_one"` before any `.shift()` or `.rolling()` call. |

## Enforced Physical Bounds (`src/config.py` & `tests/test_pipeline.py`)

| Column | Type | Allowed Range / Domain | On Violation |
|---|---|---|---|
| `pm25_lag1`, `pm25_roll3`, `pm25_roll7` | `float` | `[0.0, 600.0]` ug/m3 (or `NaN`) | Reject at CLI/API; fail `pytest` |
| `no2_lag1` | `float` | `[0.0, 400.0]` ug/m3 (or `NaN`) | Reject at CLI/API; fail `pytest` |
| `temp_c` | `float` | `[-15.0, 55.0]` °C (or `NaN`) | Reject at CLI/API; fail `pytest` |
| `rh_pct` | `float` | `[0.0, 100.0]` % (or `NaN`) | Reject at CLI/API; fail `pytest` |
| `wind_kmh` | `float` | `[0.0, 150.0]` km/h (or `NaN`) | Reject at CLI/API; fail `pytest` |
| `pressure_hpa` | `float` | `[950.0, 1060.0]` hPa (or `NaN`) | Reject at CLI/API; fail `pytest` |
| `rain_mm` | `float` | `[0.0, 500.0]` mm (or `NaN`) | Reject at CLI/API; fail `pytest` |
| `season` | `str` | `winter`, `spring`, `monsoon`, `post_monsoon` | Warn & safely zero-encode (`handle_unknown="ignore"`) |
