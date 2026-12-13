# Limitations

- Raw load overwrites on primary key: the latest value wins and correction history is not kept.
- Nuclear generation is excluded: there was no German nuclear output in the loaded period.
- Weather is reanalysis-based (Open-Meteo), not station measurements; wind is raw km/h and converted in staging.
- One location (Berlin) stands in for all of Germany. A second location would multiply rows in the hourly join.
- The price validation range (-600 to 5000 EUR/MWh) is a sanity range, not an official limit.
- Only January 2025 is loaded. The Airflow DAG is paused until more data is loaded.
- Average price is a simple hourly mean, not volume-weighted.
- DuckDB allows one writer: Windows and WSL loads must never run at the same time.
- Airflow runs in standalone mode with a SQLite metadata database (development setup).
- Not yet tested: retries, backfill, correction and late-data scenarios, malformed input, DST days outside January.
- SMARD and Open-Meteo data are CC BY 4.0; attribution is required.
