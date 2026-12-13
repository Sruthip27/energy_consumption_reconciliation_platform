import requests
from datetime import datetime, timezone

BASE = "https://www.smard.de/app/chart_data"
JAN_1_2025_MS = 1735686000000  # 2024-12-31 23:00 UTC = 2025-01-01 00:00 CET

def explore(filter_id, region, resolution="hour"):
    idx_url = f"{BASE}/{filter_id}/{region}/index_{resolution}.json"
    idx = requests.get(idx_url, timeout=60)
    print(f"\n=== {filter_id} / {region} ===")
    print("index status:", idx.status_code)
    stamps = idx.json()["timestamps"]
    print("windows in index:", len(stamps))
    start = max(t for t in stamps if t <= JAN_1_2025_MS)
    data_url = f"{BASE}/{filter_id}/{region}/{filter_id}_{region}_{resolution}_{start}.json"
    resp = requests.get(data_url, timeout=60)
    print("data status:", resp.status_code)
    payload = resp.json()
    print("meta_data:", payload.get("meta_data"))
    series = payload["series"]
    nulls = sum(1 for _, v in series if v is None)
    print("points:", len(series), "| nulls:", nulls)
    for ts, v in series[:3]:
        print(datetime.fromtimestamp(ts / 1000, tz=timezone.utc).isoformat(), v)

if __name__ == "__main__":
    explore(410, "DE")      # consumption
    explore(4169, "DE-LU")  # price candidate
    explore(4067, "DE")     # wind onshore generation