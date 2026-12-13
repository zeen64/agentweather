import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()
OW_KEY = os.getenv("OPENWEATHER_API_KEY")
AQICN_TOKEN = os.getenv("AQICN_TOKEN")

# 👇 Change these to your city
CITY = "Islamabad"
LAT, LON = 33.6844, 73.0479


def get_json(url, params):
    """Call an API and return its answer as a Python dictionary."""
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()  # stop with an error if the call failed
    return response.json()


def show(title, data):
    """Print the data nicely so we can read it."""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    print(json.dumps(data, indent=2)[:1500])  # first 1500 characters only


# 1. OpenWeather: current weather
weather = get_json(
    "https://api.openweathermap.org/data/2.5/weather",
    {"lat": LAT, "lon": LON, "appid": OW_KEY, "units": "metric"},
)
show("1. OpenWeather - weather", weather)

# 2. OpenWeather: air pollution
air = get_json(
    "https://api.openweathermap.org/data/2.5/air_pollution",
    {"lat": LAT, "lon": LON, "appid": OW_KEY},
)
show("2. OpenWeather - air pollution", air)

# 3. AQICN: air quality
aqicn = get_json(f"https://api.waqi.info/feed/geo:{LAT};{LON}/", {"token": AQICN_TOKEN})
show("3. AQICN - air quality", aqicn)

# 4. Open-Meteo: weather incl. UV (free, no key needed)
meteo = get_json(
    "https://api.open-meteo.com/v1/forecast",
    {
        "latitude": LAT,
        "longitude": LON,
        "current": "temperature_2m,relative_humidity_2m,precipitation,uv_index,wind_speed_10m,wind_direction_10m",
        "timezone": "auto",
    },
)
show("4. Open-Meteo - weather + UV", meteo)

# Summary: pick out the values we care about
print("\n" + "=" * 60)
print(f"SUMMARY for {CITY}")
print("=" * 60)
print("Temperature (OW):      ", weather["main"]["temp"], "°C")
print("Humidity (OW):         ", weather["main"]["humidity"], "%")
print("Wind speed (OW):       ", weather["wind"]["speed"], "m/s")
print("Wind direction (OW):   ", weather["wind"]["deg"], "degrees")
print("Rain last 1h (OW):     ", weather.get("rain", {}).get("1h", 0), "mm")
print("AQI (OpenWeather):     ", air["list"][0]["main"]["aqi"])
print("PM2.5 (OpenWeather):   ", air["list"][0]["components"]["pm2_5"])
print("AQI (AQICN):           ", aqicn["data"]["aqi"] if aqicn["status"] == "ok" else "error")
print("UV index (Open-Meteo): ", meteo["current"]["uv_index"])
print("Wind speed (Open-Meteo):", meteo["current"]["wind_speed_10m"], "km/h")