import os
from dotenv import load_dotenv

load_dotenv()  # reads .env into environment variables

for name in ["OPENWEATHER_API_KEY", "AQICN_TOKEN", "HOPSWORKS_API_KEY", "GROQ_API_KEY"]:
    value = os.getenv(name)
    print(f"{name}: {'OK' if value else 'MISSING'}")