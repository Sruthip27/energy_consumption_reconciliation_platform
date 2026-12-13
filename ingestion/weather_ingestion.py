import argparse
import json
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import requests

from ingestion import config
from ingestion.smard_ingestion import local_range_to_utc_ms

HOURLY_VARS = ["temperature_2m", "wind_speed_10m", "shortwave_radiation"]
COLUMNS = [
    "location_id", "weather_timestamp", "latitude", "longitude",
    *HOURLY_VARS, "ingested_at", "source_file",
]


def fetch_weather(start: date, end: date) -> pd.DataFrame:
    start_ms, end_ms = local_range_to_utc_ms(start, end)
    utc_start = datetime.fromtimestamp(start_ms / 1000, tz=timezone.utc).date()
    utc_end = datetime.fromtimestamp((end_ms - 1) / 1000, tz=timezone.utc).date()

    params = {
        "latitude": config.LATITUDE,
        "longitude": config.LONGITUDE,
        "start_date": utc_start.isoformat(),
        "end_date": utc_end.isoformat(),
        "hourly": ",".join(HOURLY_VARS),
        "timezone": "GMT",
    }
    resp = requests.get(config.OPEN_METEO_BASE_URL, params=params, timeout=60)
    resp.raise_for_status()
    payload = resp.json()

    out_dir = config.RAW_DIR / "weather"
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"{config.LOCATION_ID}_{utc_start}_{utc_end}.json"
    (out_dir / name).write_text(json.dumps(payload), encoding="utf-8")

    hourly = payload["hourly"]
    df = pd.DataFrame(hourly)
    df["weather_timestamp"] = pd.to_datetime(df.pop("time"), utc=True)
    ms = df["weather_timestamp"].map(lambda t: int(t.timestamp() * 1000))
    df = df[(ms >= start_ms) & (ms < end_ms)].copy()

    df["location_id"] = config.LOCATION_ID
    df["latitude"] = payload["latitude"]
    df["longitude"] = payload["longitude"]
    df["ingested_at"] = datetime.now(timezone.utc)
    df["source_file"] = name
    return df[COLUMNS].reset_index(drop=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True, help="YYYY-MM-DD (Europe/Berlin)")
    parser.add_argument("--end", required=True, help="YYYY-MM-DD inclusive")
    args = parser.parse_args()
    df = fetch_weather(date.fromisoformat(args.start), date.fromisoformat(args.end))
    print(f"raw_weather: {len(df)} rows")
    print("nulls per column:")
    print(df[HOURLY_VARS].isna().sum().to_string())
    print(df[["weather_timestamp", *HOURLY_VARS]].head(3).to_string(index=False))
    print(df[HOURLY_VARS].describe().loc[["min", "max"]].to_string())