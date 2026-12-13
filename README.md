# Energy Consumption Reconciliation Platform

A reproducible data-engineering project. It loads public German electricity data (SMARD) and Berlin weather (Open-Meteo) into DuckDB, transforms it with dbt, reconciles the raw and mart layers, produces an HTML report, and orchestrates the run with Airflow.

> **Status: partial.** The core pipeline is built and verified for **January 2025 only**. See "Not yet done".

## Data and attribution
- SMARD electricity consumption, generation (11 sources) and day-ahead prices. Credit: **Bundesnetzagentur | SMARD.de** (CC BY 4.0).
- Hourly weather for Berlin from **Weather data by Open-Meteo.com** (CC BY 4.0).
- Public data only. No confidential or employer data.

## Architecture
`ingestion` -> raw tables (DuckDB) -> dbt staging -> `int_energy_weather_hourly` -> `fct_daily_energy` and `fct_reconciliation_daily` -> HTML report. Airflow runs the chain. Details: [docs/architecture.md](docs/architecture.md), [docs/design_decisions.md](docs/design_decisions.md).

## Verified results (January 2025)
| Check | Result |
|---|---|
| Raw rows (consumption / prices / weather) | 744 each |
| Raw generation rows | 8,184 (11 sources x 744 h) |
| Rejected rows | 0 |
| Reload of the same range | Row counts unchanged (idempotent) |
| `int_energy_weather_hourly` | 744 hourly rows, no nulls in core fields |
| `fct_daily_energy` | 31 days, 24 hours each; consumption 44,170,689.75 MWh equals raw |
| dbt data tests | 43 passed |
| dbt source freshness | 4 of 4 sources passed |
| Reconciliation | 31 of 31 days match (tolerance 0.001 MWh) |
| Airflow `dags test` (2025-01-15) | 4 of 4 tasks succeeded, about 53 s |
| Airflow UI run (logical date 2025-01-21) | 4 of 4 tasks succeeded, 1m27s, reload idempotent |

## Repository layout
- `ingestion/` - SMARD and weather download, validation, raw load
- `dbt_energy_platform/` - dbt project (staging, intermediate, marts, tests)
- `reconciliation/` - reconciliation assets
- `reports/` - report generator; output in `reports/output/reconciliation_report.html`
- `orchestration/dags/` - Airflow DAG `energy_reconciliation_daily`
- `docs/` - documentation, including the [runbook](docs/RUNBOOK.md)
- `data/` - generated data (ignored by Git except placeholders)

## Quick start
See [docs/RUNBOOK.md](docs/RUNBOOK.md) for all commands.

## Not yet done
- Retry demonstration with a deliberate failure
- Airflow backfill over a date range
- Scenario tests: rerun, correction, late-arriving, malformed data
- Data beyond January 2025 and enabling the daily schedule
- Docker Compose (optional)

Known limitations: [docs/limitations.md](docs/limitations.md).
