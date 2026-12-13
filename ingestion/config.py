import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
VALIDATION_DIR = PROJECT_ROOT / "data" / "validation"
WAREHOUSE_PATH = PROJECT_ROOT / "data" / "warehouse" / "energy.duckdb"

SMARD_BASE_URL = os.getenv("SMARD_BASE_URL", "https://www.smard.de/app/chart_data")
OPEN_METEO_BASE_URL = os.getenv(
    "OPEN_METEO_BASE_URL", "https://archive-api.open-meteo.com/v1/archive"
)
LATITUDE = float(os.getenv("LATITUDE", "52.52"))
LONGITUDE = float(os.getenv("LONGITUDE", "13.41"))
LOCATION_ID = "berlin"

SMARD_RESOLUTION = "hour"
LOCAL_TZ = "Europe/Berlin"

# series_id -> (SMARD filter id, region, raw table)
SMARD_SERIES = {
    "consumption_total": (410, "DE", "raw_smard_consumption"),
    "price_day_ahead": (4169, "DE-LU", "raw_smard_prices"),
    "gen_lignite": (1223, "DE", "raw_smard_generation"),
    "gen_wind_offshore": (1225, "DE", "raw_smard_generation"),
    "gen_hydro": (1226, "DE", "raw_smard_generation"),
    "gen_other_conventional": (1227, "DE", "raw_smard_generation"),
    "gen_other_renewable": (1228, "DE", "raw_smard_generation"),
    "gen_biomass": (4066, "DE", "raw_smard_generation"),
    "gen_wind_onshore": (4067, "DE", "raw_smard_generation"),
    "gen_solar": (4068, "DE", "raw_smard_generation"),
    "gen_hard_coal": (4069, "DE", "raw_smard_generation"),
    "gen_pumped_storage": (4070, "DE", "raw_smard_generation"),
    "gen_natural_gas": (4071, "DE", "raw_smard_generation"),
}