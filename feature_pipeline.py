import os
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests
from dotenv import load_dotenv

from aqi import us_aqi
from config import LAT, LON

load_dotenv()
OW_KEY = os.getenv("OPENWEATHER_API_KEY")


def get_json(url, params):
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def fetch_weather(past_days):
    """Hourly weather from Open-Meteo for the last `past_days` days."""
    data = get_json(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": LAT,
            "longitude": LON,
            "hourly": "temperature_2m,relative_humidity_2m,precipitation,uv_index,wind_speed_10m,wind_direction_10m",
            "wind_speed_unit": "ms",  # m/s, same unit as OpenWeather
            "past_days": past_days,
            "forecast_days": 1,
            "timezone": "UTC",
        },
    )
    df = pd.DataFrame(data["hourly"])
    df["timestamp"] = pd.to_datetime(df["time"], utc=True)
    df = df.drop(columns=["time"])
    df = df.rename(
        columns={
            "temperature_2m": "temperature_c",
            "relative_humidity_2m": "humidity_pct",
            "precipitation": "precip_mm",
            "wind_speed_10m": "wind_speed_ms",
            "wind_direction_10m": "wind_dir_deg",
        }
    )
    return df


def fetch_air(start, end):
    """Hourly air pollution history from OpenWeather between start and end."""
    data = get_json(
        "http://api.openweathermap.org/data/2.5/air_pollution/history",
        {
            "lat": LAT,
            "lon": LON,
            "start": int(start.timestamp()),  # API wants Unix time (seconds)
            "end": int(end.timestamp()),
            "appid": OW_KEY,
        },
    )
    rows = []
    for item in data["list"]:
        rows.append(
            {
                "timestamp": pd.to_datetime(item["dt"], unit="s", utc=True),
                "pm2_5": item["components"]["pm2_5"],
                "pm10": item["components"]["pm10"],
                "no2": item["components"]["no2"],
                "o3": item["components"]["o3"],
                "co": item["components"]["co"],
            }
        )
    return pd.DataFrame(rows)


def build_raw(past_days=7):
    """Fetch both sources and merge them into ONE row per hour."""
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = now - timedelta(days=past_days)

    weather = fetch_weather(past_days)
    air = fetch_air(start, now)

    # Time-align: match rows from both tables that have the same timestamp
    df = pd.merge(weather, air, on="timestamp", how="left")

    # Keep only the past (Open-Meteo also returns future forecast hours)
    df = df[(df["timestamp"] >= start) & (df["timestamp"] <= now)]

    # Our own US AQI from PM2.5 and PM10
    df["us_aqi"] = [us_aqi(p25, p10) for p25, p10 in zip(df["pm2_5"], df["pm10"])]

    return df.sort_values("timestamp").reset_index(drop=True)


if __name__ == "__main__":
    df = build_raw(past_days=7)
    print(df.head(10))
    print("\nShape (rows, columns):", df.shape)
    print("\nMissing values per column:")
    print(df.isna().sum())

    os.makedirs("data", exist_ok=True)
    df.to_csv("data/raw_last7days.csv", index=False)
    print("\nSaved to data/raw_last7days.csv")