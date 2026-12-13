from __future__ import annotations

from datetime import timedelta

import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG
from airflow.timetables.interval import CronDataIntervalTimetable

PROJECT = "/mnt/c/Users/Sruthi/energy_consumption_reconciliation_platform"
VENV_BIN = "/root/venvs/energy_project/bin"
PY = f"{VENV_BIN}/python"
DBT = f"{VENV_BIN}/dbt"
DBT_DIR = f"{PROJECT}/dbt_energy_platform"

default_args = {
    "owner": "data-engineering",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "execution_timeout": timedelta(minutes=30),
}

with DAG(
    dag_id="energy_reconciliation_daily",
    description="SMARD + Open-Meteo ingestion, dbt models/tests, reconciliation report",
    start_date=pendulum.datetime(2025, 1, 1, tz="Europe/Berlin"),
    schedule=CronDataIntervalTimetable("0 6 * * *", timezone="Europe/Berlin"),
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["energy", "reconciliation", "dbt"],
) as dag:

    ingest_and_load = BashOperator(
        task_id="ingest_and_load",
        bash_command=(
            f"cd {PROJECT} && {PY} -m ingestion.load_raw "
            "--start {{ ds }} --end {{ ds }}"
        ),
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"cd {DBT_DIR} && {DBT} run --profiles-dir .",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"cd {DBT_DIR} && {DBT} test --profiles-dir .",
    )

    build_report = BashOperator(
        task_id="build_report",
        bash_command=f"cd {PROJECT} && {PY} reports/generate_reconciliation_report.py",
    )

    ingest_and_load >> dbt_run >> dbt_test >> build_report