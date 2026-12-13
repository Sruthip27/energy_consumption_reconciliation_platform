import argparse
import json
from datetime import date, datetime, timezone

import duckdb

from ingestion import config, validation
from ingestion.smard_ingestion import ingest_smard, local_range_to_utc_ms
from ingestion.weather_ingestion import fetch_weather

SMARD_DDL = """
create table if not exists raw.{table} (
    source_timestamp timestamptz not null,
    source_system varchar not null,
    series_id varchar not null,
    filter_id integer,
    region varchar,
    resolution varchar,
    value double,
    ingested_at timestamptz,
    source_file varchar,
    primary key (source_timestamp, source_system, series_id)
)
"""

WEATHER_DDL = """
create table if not exists raw.raw_weather (
    location_id varchar not null,
    weather_timestamp timestamptz not null,
    latitude double,
    longitude double,
    temperature_2m double,
    wind_speed_10m double,
    shortwave_radiation double,
    ingested_at timestamptz,
    source_file varchar,
    primary key (location_id, weather_timestamp)
)
"""


def upsert(con, table: str, df) -> None:
    cols = ", ".join(df.columns)
    con.register("incoming", df)
    con.execute(
        f"insert or replace into raw.{table} ({cols}) select {cols} from incoming"
    ).fetchall()
    con.unregister("incoming")


def row_count(con, table: str) -> int:
    return con.execute(f"select count(*) from raw.{table}").fetchall()[0][0]

def main(start: date, end: date) -> None:
    config.WAREHOUSE_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    start_ms, end_ms = local_range_to_utc_ms(start, end)

    summary = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "start": start.isoformat(),
        "end": end.isoformat(),
        "tables": {},
    }

    con = duckdb.connect(str(config.WAREHOUSE_PATH))
    con.execute("create schema if not exists raw")
    for t in ("raw_smard_generation", "raw_smard_consumption", "raw_smard_prices"):
        con.execute(SMARD_DDL.format(table=t))
    con.execute(WEATHER_DDL)

    results = []
    for table, df in ingest_smard(start, end).items():
        valid, rejected = validation.validate_smard(df, table)
        missing = validation.missing_hours(valid, "series_id", start_ms, end_ms)
        results.append((table, df, valid, rejected, missing))

    wdf = fetch_weather(start, end)
    valid, rejected = validation.validate_weather(wdf)
    missing = validation.missing_hours(valid, "location_id", start_ms, end_ms)
    results.append(("raw_weather", wdf, valid, rejected, missing))

    for table, fetched, valid, rejected, missing in results:
        if valid.empty:
            raise ValueError(f"No valid rows for {table}; refusing to load.")
        if not rejected.empty:
            rejected.to_csv(config.VALIDATION_DIR / f"rejected_{table}.csv", index=False)
        before = row_count(con, table)
        upsert(con, table, valid)
        after = row_count(con, table)
        summary["tables"][table] = {
            "fetched": len(fetched),
            "valid": len(valid),
            "rejected": len(rejected),
            "missing_hours": missing,
            "rows_before": before,
            "rows_after": after,
        }
        print(f"{table:<22} fetched={len(fetched):>5} valid={len(valid):>5} "
              f"rejected={len(rejected):>3} rows_before={before:>5} rows_after={after:>5}")

    (config.VALIDATION_DIR / "validation_summary.json").write_text(
        json.dumps(summary, indent=2, default=str), encoding="utf-8"
    )
    con.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    args = parser.parse_args()
    main(date.fromisoformat(args.start), date.fromisoformat(args.end))