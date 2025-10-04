# =======================
# Install required packages first:
# pip install requests pandas sqlalchemy psycopg2-binary
# =======================

import requests
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
from datetime import date

# =======================
# Config
# =======================
API_KEY = "YOUR_OPENWEATHER_API_KEY"  # keep private
CITY = "Patna"

# PostgreSQL connection settings
USER = "postgres"
PASSWORD = "YOUR_PG_PASSWORD"  # do NOT push this to GitHub, use environment variable instead
HOST = "localhost"
PORT = 5432
DB = "sales_weatherinfo_db"

# Connection string (password is URL-encoded in case it has special chars)
PG_CONN_STRING = f"postgresql+psycopg2://{USER}:{quote_plus(PASSWORD)}@{HOST}:{PORT}/{DB}"

# =======================
# Fetch weather
# =======================
def fetch_weather(api_key: str, city: str) -> dict:
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key.strip(), "units": "metric"}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    return {
        "weather_date": date.today(),
        "city": city,
        "temp_c": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "description": data["weather"][0]["description"]
    }

# =======================
# Ensure table exists
# =======================
def ensure_weather_table(engine):
    ddl = """
    CREATE TABLE IF NOT EXISTS weather (
        weather_date DATE NOT NULL,
        city VARCHAR(100) NOT NULL,
        temp_c DECIMAL(5,2),
        humidity INT,
        description VARCHAR(255)
    )
    """
    with engine.begin() as conn:
        conn.execute(text(ddl))

# =======================
# Store weather
# =======================
def store_weather_to_db(weather_data: dict, conn_string: str):
    engine = create_engine(conn_string, pool_pre_ping=True)
    ensure_weather_table(engine)
    try:
        df = pd.DataFrame([weather_data])
        df.to_sql("weather", engine, if_exists="append", index=False)
        print(f"Weather data for {weather_data['city']} stored successfully in PostgreSQL.")
    finally:
        engine.dispose()

# =======================
# Main
# =======================
def main():
    weather = fetch_weather(API_KEY, CITY)
    store_weather_to_db(weather, PG_CONN_STRING)

if __name__ == "__main__":
    main()
