# Design decisions

| Decision | Reason | Trade-off |
|---|---|---|
| January 2025 as the first period | Fixed past month gives reproducible results; the range is a parameter | Small data volume |
| DuckDB | Embedded, one local file, no server | Single writer |
| Raw load with primary key + INSERT OR REPLACE | Idempotent reloads; corrections overwrite; late hours insert at their timestamp | Correction history is lost |
| Validation in Python and again in dbt staging | Two lines of defence; rejected rows are written to CSV | Some duplicated rules |
| Daily totals by Europe/Berlin date | German days start at 23:00 UTC in winter; DST days have 23 or 25 hours | Needs timezone care |
| Hourly spine = union of all timestamps | A gap in one source stays visible as NULL | More NULL handling |
| Independent source path in reconciliation | Compares raw directly with the mart so lost, duplicated or altered rows show up | Extra model |
| Mismatch test has severity warn | The report is still produced and shows the mismatch | A real mismatch does not stop the run |
| Failing dbt tests stop the chain | No report is built on invalid data | - |
| Logic in scripts and dbt, Airflow only orchestrates | Everything runs without Airflow | - |
| `max_active_runs=1`, `catchup=False` | DuckDB single writer; history loaded explicitly | Backfill is manual |
| Two WSL venvs (project, Airflow) | Airflow's pinned dependencies cannot conflict with dbt's | Two environments to maintain |
| Report is standard library + duckdb, read-only | Self-contained HTML; cannot modify the warehouse | Basic styling |
