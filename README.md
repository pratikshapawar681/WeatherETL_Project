# Multi-City Weather ETL

Fetches weather data for multiple cities from OpenWeather API, stores it in MongoDB, and provides daily min/avg/max temperature summaries. Scheduled to run daily using Python `schedule`.

## Requirements
- Python 3.x
- `requests`, `pandas`, `pymongo`, `schedule`
- MongoDB running locally or via Atlas

## Usage
1. Set OpenWeather API key as environment variable.
2. Run the script:
   ```bash
   python weather_etl.py
