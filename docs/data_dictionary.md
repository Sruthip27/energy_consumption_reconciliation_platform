# Data dictionary (partial)

## Raw schema
| Table | Grain / primary key | Rows (Jan 2025) |
|---|---|---|
| `raw.raw_smard_consumption` | source_timestamp, source_system, series_id | 744 |
| `raw.raw_smard_prices` | source_timestamp, source_system, series_id | 744 |
| `raw.raw_smard_generation` | source_timestamp, source_system, series_id | 8,184 |
| `raw.raw_weather` | location_id, weather_timestamp | 744 |

Common raw columns include `series_id`, `filter_id`, `region`, `ingested_at` and `source_file`.

## Staging, intermediate and marts
| Model | Grain | Notes |
|---|---|---|
| `stg_smard_consumption` | hour | `consumption_mwh`, `timestamp_local`, `report_date` |
| `stg_smard_prices` | hour | `price_eur_per_mwh` |
| `stg_smard_generation` | hour x source | `generation_mwh`, `energy_source`, `generation_key` (md5) |
| `stg_weather` | hour | temperature, wind km/h and m/s, radiation W/m2, `is_complete` |
| `int_energy_weather_hourly` | `timestamp_utc` | 744 rows; generation summed over 11 sources |
| `fct_daily_energy` | `report_date` | metrics in [metric_definitions.md](metric_definitions.md) |
| `fct_reconciliation_daily` | `report_date` | three checks and an overall status |

TODO: add the full column list with types from `dbt docs generate`.
