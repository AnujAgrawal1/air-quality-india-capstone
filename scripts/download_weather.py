"""
Download hourly meteorological data from Open-Meteo Historical Weather API
Source: Open-Meteo (ERA5 reanalysis — free, no API key required)
Cities: Delhi, Mumbai, Hyderabad
Variables: temperature, humidity, wind speed/direction, rainfall, pressure, solar radiation
Date range: 2022-01-01 to 2023-12-31
"""

import requests
import pandas as pd
import time
import os

# ── Config ────────────────────────────────────────────────────────────────────
BASE_URL   = "https://archive-api.open-meteo.com/v1/archive"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "weather")
os.makedirs(OUTPUT_DIR, exist_ok=True)

DATE_FROM = "2023-01-01"
DATE_TO   = "2025-12-31"

CITIES = {
    "Delhi":     {"latitude": 28.6139, "longitude": 77.2090},
    "Mumbai":    {"latitude": 19.0760, "longitude": 72.8777},
    "Hyderabad": {"latitude": 17.3850, "longitude": 78.4867},
}

# All meteorological variables needed by the synopsis
HOURLY_VARS = [
    "temperature_2m",           # Ambient temperature (°C)
    "relative_humidity_2m",     # Relative humidity (%)
    "wind_speed_10m",           # Wind speed (m/s)
    "wind_direction_10m",       # Wind direction (°)
    "precipitation",            # Rainfall (mm)
    "surface_pressure",         # Atmospheric pressure (hPa)
    "shortwave_radiation",      # Solar radiation (W/m²)
    "apparent_temperature",     # Feels-like temperature (bonus feature)
    "cloud_cover",              # Cloud cover % (bonus feature)
]

RENAME_MAP = {
    "temperature_2m":          "temperature",
    "relative_humidity_2m":    "humidity",
    "wind_speed_10m":          "wind_speed",
    "wind_direction_10m":      "wind_direction",
    "precipitation":           "rainfall",
    "surface_pressure":        "pressure",
    "shortwave_radiation":     "solar_radiation",
    "apparent_temperature":    "apparent_temperature",
    "cloud_cover":             "cloud_cover",
}

HEADERS = {
    "Accept": "application/json",
    "User-Agent": "AirQualityCapstone/1.0 (research project)"
}

# ── Helpers ───────────────────────────────────────────────────────────────────

def fetch_weather(city: str, lat: float, lon: float) -> pd.DataFrame:
    """Fetch all hourly weather for a city from Open-Meteo archive API."""
    params = {
        "latitude":         lat,
        "longitude":        lon,
        "start_date":       DATE_FROM,
        "end_date":         DATE_TO,
        "hourly":           ",".join(HOURLY_VARS),
        "wind_speed_unit":  "ms",       # metres per second (consistent with synopsis)
        "timezone":         "Asia/Kolkata",
    }

    print(f"  Fetching weather for {city} ({lat}, {lon}) ...", end=" ", flush=True)

    resp = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    hourly = data.get("hourly", {})
    times  = hourly.get("time", [])

    if not times:
        print("No data returned.")
        return pd.DataFrame()

    df = pd.DataFrame({"datetime_local": times})
    for var in HOURLY_VARS:
        df[var] = hourly.get(var)

    df = df.rename(columns=RENAME_MAP)
    df["datetime_local"] = pd.to_datetime(df["datetime_local"])
    df["city"]      = city
    df["latitude"]  = lat
    df["longitude"] = lon

    # Reorder columns
    cols = ["datetime_local", "city", "latitude", "longitude"] + list(RENAME_MAP.values())
    df = df[[c for c in cols if c in df.columns]]

    print(f"{len(df)} rows")
    return df


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Open-Meteo Historical Weather Download")
    print(f"Cities    : {', '.join(CITIES.keys())}")
    print(f"Variables : {', '.join(RENAME_MAP.values())}")
    print(f"Date range: {DATE_FROM} to {DATE_TO}")
    print("=" * 60)

    all_frames = []

    for city, coords in CITIES.items():
        print(f"\n[{city}]")
        try:
            df = fetch_weather(city, coords["latitude"], coords["longitude"])
        except requests.exceptions.RequestException as e:
            print(f"  [!] Failed: {e}")
            continue

        if df.empty:
            continue

        out_path = os.path.join(OUTPUT_DIR, f"{city.lower()}_weather.csv")
        df.to_csv(out_path, index=False)
        print(f"  Saved : {out_path}")
        print(f"  Shape : {df.shape[0]} rows x {df.shape[1]} cols")
        print(f"  Range : {df['datetime_local'].min()} -> {df['datetime_local'].max()}")

        # Check for missing values
        missing = df[list(RENAME_MAP.values())].isnull().sum()
        missing = missing[missing > 0]
        if not missing.empty:
            print(f"  Missing values:\n{missing.to_string()}")
        else:
            print("  No missing values in weather variables.")

        all_frames.append(df)
        time.sleep(1)

    # Save combined file
    if all_frames:
        combined = pd.concat(all_frames, ignore_index=True)
        combined_path = os.path.join(OUTPUT_DIR, "all_cities_weather.csv")
        combined.to_csv(combined_path, index=False)
        print(f"\nCombined file saved: {combined_path}")
        print(f"Total rows: {len(combined):,}")

    print("\nDone. Weather files saved to:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
