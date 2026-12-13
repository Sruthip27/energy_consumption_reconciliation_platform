import pandas as pd

PRICE_MIN, PRICE_MAX = -600.0, 5000.0  # sanity range, EUR/MWh
NON_NEGATIVE_TABLES = {"raw_smard_consumption", "raw_smard_generation"}
SMARD_KEY = ["source_timestamp", "source_system", "series_id"]
WEATHER_KEY = ["location_id", "weather_timestamp"]
WEATHER_VARS = ["temperature_2m", "wind_speed_10m", "shortwave_radiation"]


def _split(df: pd.DataFrame):
    rejected = df[df["reject_reason"].notna()].copy()
    valid = df[df["reject_reason"].isna()].drop(columns="reject_reason").copy()
    return valid.reset_index(drop=True), rejected.reset_index(drop=True)


def _flag(df: pd.DataFrame, mask: pd.Series, reason: str) -> None:
    df.loc[mask & df["reject_reason"].isna(), "reject_reason"] = reason


def validate_smard(df: pd.DataFrame, table: str):
    df = df.copy()
    df["reject_reason"] = None
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    _flag(df, df["source_timestamp"].isna(), "missing_timestamp")
    _flag(df, df["value"].isna(), "missing_or_non_numeric_value")
    if table in NON_NEGATIVE_TABLES:
        _flag(df, df["value"] < 0, "negative_value")
    if table == "raw_smard_prices":
        _flag(df, (df["value"] < PRICE_MIN) | (df["value"] > PRICE_MAX), "price_out_of_range")
    _flag(df, df.duplicated(subset=SMARD_KEY, keep="last"), "duplicate_key")
    return _split(df)


def validate_weather(df: pd.DataFrame):
    df = df.copy()
    df["reject_reason"] = None
    for col in WEATHER_VARS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    _flag(df, df["weather_timestamp"].isna(), "missing_timestamp")
    _flag(df, df[WEATHER_VARS].isna().all(axis=1), "all_measurements_missing")
    _flag(df, (df["temperature_2m"] < -60) | (df["temperature_2m"] > 60), "temperature_out_of_range")
    _flag(df, df["wind_speed_10m"] < 0, "negative_wind_speed")
    _flag(df, (df["shortwave_radiation"] < 0) | (df["shortwave_radiation"] > 1500), "radiation_out_of_range")
    _flag(df, df.duplicated(subset=WEATHER_KEY, keep="last"), "duplicate_key")
    return _split(df)


def missing_hours(valid: pd.DataFrame, group_col: str, start_ms: int, end_ms: int) -> dict:
    expected = (end_ms - start_ms) // 3_600_000
    counts = valid.groupby(group_col).size()
    return {str(k): int(expected - n) for k, n in counts.items()}