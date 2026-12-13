import argparse
import json
import time
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from ingestion import config

TZ = ZoneInfo(config.LOCAL_TZ)

COLUMNS = [
    "source_timestamp", "source_system", "series_id", "filter_id", "region",
    "resolution", "value", "ingested_at", "source_file",
]


def local_range_to_utc_ms(start: date, end: date) -> tuple[int, int]:
    """Inclusive local dates -> [start_ms, end_ms) in UTC milliseconds."""
    s = datetime.combine(start, datetime.min.time(), tzinfo=TZ)
    e = datetime.combine(end + timedelta(days=1), datetime.min.time(), tzinfo=TZ)
    return int(s.timestamp() * 1000), int(e.timestamp() * 1000)


def get_json(url: str, retries: int = 3) -> dict:
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            return resp.json()
        except (requests.RequestException, ValueError) as exc:
            if attempt == retries:
                raise
            print(f"  retry {attempt}/{retries} after error: {exc}")
            time.sleep(2 * attempt)


def fetch_series(series_id, filter_id, region, start_ms, end_ms, ingested_at):
    res = config.SMARD_RESOLUTION
    base = config.SMARD_BASE_URL
    index = get_json(f"{base}/{filter_id}/{region}/index_{res}.json")["timestamps"]
    first = max(t for t in index if t <= start_ms)
    windows = [t for t in index if first <= t < end_ms]

    out_dir = config.RAW_DIR / "smard" / series_id
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for w in windows:
        name = f"{filter_id}_{region}_{res}_{w}.json"
        payload = get_json(f"{base}/{filter_id}/{region}/{name}")
        (out_dir / name).write_text(json.dumps(payload), encoding="utf-8")
        for ts, value in payload["series"]:
            if start_ms <= ts < end_ms:
                rows.append(
                    {
                        "source_timestamp": pd.to_datetime(ts, unit="ms", utc=True),
                        "source_system": "smard",
                        "series_id": series_id,
                        "filter_id": filter_id,
                        "region": region,
                        "resolution": res,
                        "value": value,
                        "ingested_at": ingested_at,
                        "source_file": name,
                    }
                )
        time.sleep(0.2)
    return pd.DataFrame(rows, columns=COLUMNS)


def ingest_smard(start: date, end: date) -> dict[str, pd.DataFrame]:
    start_ms, end_ms = local_range_to_utc_ms(start, end)
    ingested_at = datetime.now(timezone.utc)
    frames: dict[str, list[pd.DataFrame]] = {}
    for series_id, (filter_id, region, table) in config.SMARD_SERIES.items():
        df = fetch_series(series_id, filter_id, region, start_ms, end_ms, ingested_at)
        status = "" if len(df) else "  <-- EMPTY, check this series"
        print(f"{series_id:<24} {len(df):>5} rows  nulls={df['value'].isna().sum()}{status}")
        frames.setdefault(table, []).append(df)
    return {t: pd.concat(dfs, ignore_index=True) for t, dfs in frames.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True, help="YYYY-MM-DD (Europe/Berlin)")
    parser.add_argument("--end", required=True, help="YYYY-MM-DD inclusive")
    args = parser.parse_args()
    tables = ingest_smard(date.fromisoformat(args.start), date.fromisoformat(args.end))
    for table, df in tables.items():
        print(f"{table}: {len(df)} rows")