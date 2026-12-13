# Orchestration notes

- DAG: `orchestration/dags/energy_reconciliation_daily` file `energy_reconciliation_dag.py`; `CronDataIntervalTimetable("0 6 * * *", Europe/Berlin)`.
- `{{ ds }}` is passed to ingestion as `--start` and `--end`.
- Verified: `airflow dags test ... 2025-01-15`, and a UI run for logical date 2025-01-21 (4 of 4 tasks).

## Lessons learned
- A future DAG `start_date` (2026-12-14) made manual runs for 2025 dates finish in about 120 ms with 0 task instances. The trigger dialog warned "No task will run". Adding an earlier `start_date` in `default_args` did not help.
- Fix: keep `start_date` at 2025-01-01, keep the DAG **paused**, and trigger historical runs with **Drain** so no scheduled runs are created.
- `airflow dags test` runs leave no task logs in the UI; scheduler/UI runs do.
- Only one run per logical date is allowed.
- Before enabling the schedule, load data up to the current date.
