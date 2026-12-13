# Metric definitions

## `fct_daily_energy` (one row per Europe/Berlin local date)
| Metric | Definition |
|---|---|
| `total_consumption_mwh` | Sum of hourly consumption for the local day |
| `total_generation_mwh` | Sum of hourly generation across the 11 sources |
| `avg_price_eur_per_mwh` | Simple mean of hourly day-ahead prices (not volume-weighted) |
| `max_price_eur_per_mwh` | Highest hourly price of the day |
| `avg_temperature_c` | Mean hourly temperature in Berlin |
| `hourly_record_count` | Number of hourly rows (23, 24 or 25 on DST days) |
| `consumption_record_count` | Hours with a consumption value |

The mart is not rounded; round only for display.

## `fct_reconciliation_daily`
| Check | Rule |
|---|---|
| Consumption total | Source vs mart difference within 0.001 MWh (`reconciliation_tolerance_mwh`) |
| Generation total | Same tolerance |
| Consumption record count | Must match exactly |
| `reconciliation_status` | MATCH only if all three match; a day present on one side only is a MISMATCH |

Verified for January 2025: 31 of 31 days MATCH.
