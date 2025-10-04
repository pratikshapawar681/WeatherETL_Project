import os
import requests
from datetime import datetime, timezone
from pymongo import MongoClient, ASCENDING
import schedule
import time

# =======================
# Config
# =======================
API_KEY = os.getenv("OPENWEATHER_API_KEY")  # set this in your system environment
CITIES = ["London", "New York", "Tokyo", "Delhi"]
MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017")
DB_NAME = "multi_city_weather"
WEATHER_COL = "weather_data"

# =======================
# Helpers
# =======================
def fetch_weather(city: str) -> dict:
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    return {
        "city": city,
        "weather_date": datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0),
        "temp_c": float(data["main"]["temp"]),
        "humidity": int(data["main"]["humidity"]),
        "description": data["weather"][0]["description"],
        "fetched_at": datetime.now(timezone.utc)
    }

def ensure_indexes(col):
    col.create_index([("weather_date", ASCENDING), ("city", ASCENDING)], unique=True)
    col.create_index([("city", ASCENDING), ("weather_date", ASCENDING)])

def upsert_weather(doc: dict, col):
    col.update_one(
        {"weather_date": doc["weather_date"], "city": doc["city"]},
        {"$set": doc},
        upsert=True
    )

def daily_summary(col):
    pipeline = [
        {"$group": {
            "_id": "$city",
            "min_temp": {"$min": "$temp_c"},
            "avg_temp": {"$avg": "$temp_c"},
            "max_temp": {"$max": "$temp_c"},
            "count": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}}
    ]
    results = col.aggregate(pipeline)
    for r in results:
        print(r)

# =======================
# Main ETL
# =======================
def main():
    client = MongoClient(MONGO_URI)
    col = client[DB_NAME][WEATHER_COL]
    ensure_indexes(col)

    for city in CITIES:
        try:
            weather_doc = fetch_weather(city)
            upsert_weather(weather_doc, col)
            print(f"Stored weather for {city} on {weather_doc['weather_date'].date()}")
        except Exception as e:
            print(f"Error fetching {city}: {e}")

    # Show daily summary after ETL
    daily_summary(col)

# =======================
# Schedule ETL
# =======================
schedule.every().day.at("08:00").do(main)  # run daily at 08:00 UTC

if __name__ == "__main__":
    while True:
        schedule.run_pending()
        time.sleep(60)
