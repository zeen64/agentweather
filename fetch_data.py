import os
from datetime import datetime, timezone

import pandas as pd
import requests
from dotenv import load_dotenv

from aqi import us_aqi

load_dotenv()
OW_KEY = os.getenv("OPENWEATHER_API_KEY")
AQICN_TOKEN = os.getenv("AQICN_TOKEN")

CITY = "Islamabad"
LAT, LON = 33.6844, 73.0479
CSV_FILE = "data/observations.csv"


def get_json(url, params):
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


def fetch_current():
    """Call all APIs and return ONE clean row as a table (DataFrame)."""
    weather = get_json(
        "https://api.openweathermap.org/data/2.5/weather",
        {"lat": LAT, "lon": LON, "appid": OW_KEY, "units": "metric"},
    )
    air = get_json(
        "https://api.openweathermap.org/data/2.5/air_pollution",
        {"lat": LAT, "lon": LON, "appid": OW_KEY},
    )
    meteo = get_json(
        "https://api.open-meteo.com/v1/forecast",
        {"latitude": LAT, "longitude": LON, "current": "uv_index", "timezone": "UTC"},
    )

    # AQICN is sometimes down, so if it fails, we keep going with None (missing)
    try:
        aqicn = get_json(f"https://api.waqi.info/feed/geo:{LAT};{LON}/", {"token": AQICN_TOKEN})
        value = aqicn["data"]["aqi"]
        aqicn_aqi = value if isinstance(value, (int, float)) else None
    except Exception as error:
        print("AQICN failed:", error)
        aqicn_aqi = None

    # Round time down to the hour, e.g. 14:37 -> 14:00
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)

    row = {
        "timestamp": now,
        "temperature_c": weather["main"]["temp"],
        "humidity_pct": weather["main"]["humidity"],
        "wind_speed_ms": weather["wind"]["speed"],
        "wind_dir_deg": weather["wind"].get("deg"),
        "precip_mm": weather.get("rain", {}).get("1h", 0.0),
        "uv_index": meteo["current"]["uv_index"],
        "pm2_5": air["list"][0]["components"]["pm2_5"],
        "pm10": air["list"][0]["components"]["pm10"],
        "ow_aqi_1to5": air["list"][0]["main"]["aqi"],
        "aqicn_aqi": aqicn_aqi,
        "us_aqi": us_aqi(air["list"][0]["components"]["pm2_5"], air["list"][0]["components"]["pm10"]),
    }
    return pd.DataFrame([row])


if __name__ == "__main__":
    df = fetch_current()
    print(df.T)  # .T flips the table so it's easier to read

    # Add this row to the CSV file (create the file the first time)
    os.makedirs("data", exist_ok=True)
    first_time = not os.path.exists(CSV_FILE)
    df.to_csv(CSV_FILE, mode="a", header=first_time, index=False)
    print(f"\nSaved to {CSV_FILE}")