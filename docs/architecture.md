# Architecture

```mermaid
flowchart LR
  A[SMARD API] --> C[ingestion: validate and load]
  B[Open-Meteo Berlin] --> C
  C --> D[(DuckDB raw schema)]
  D --> E[dbt staging views]
  E --> F[int_energy_weather_hourly]
  F --> G[fct_daily_energy]
  D --> H[fct_reconciliation_daily]
  G --> H
  H --> I[HTML report]
```

## Layers
- **Raw (schema `raw`):** four tables with primary keys; loaded with INSERT OR REPLACE, so reloads are idempotent. Invalid rows go to `data/validation/rejected_<table>.csv`.
- **Staging (views):** typing, renaming, deduplication (newest `ingested_at` wins), UTC to Europe/Berlin conversion, defensive filters. No business logic.
- **Intermediate:** `int_energy_weather_hourly`, one row per `timestamp_utc`; spine is the union of all timestamps, then LEFT JOINs so a missing hour stays visible.
- **Marts (tables):** `fct_daily_energy` (one row per local date) and `fct_reconciliation_daily`.
- **Reconciliation:** the source side reads raw tables directly, independent of staging and the mart, and is compared with the mart on consumption total, generation total and consumption record count.
- **Report:** `reports/generate_reconciliation_report.py` opens DuckDB read-only and writes a self-contained HTML file.

## Airflow
`ingest_and_load` -> `dbt_run` -> `dbt_test` -> `build_report`. Tasks only call scripts; no business logic lives in the DAG. Settings: `max_active_runs=1`, retries=2 with a 5-minute delay, 30-minute timeout, `catchup=False`.
