"""
Download hourly air quality data from Open-Meteo Air Quality API
Source: CAMS (Copernicus Atmosphere Monitoring Service) via open-meteo.com
        Free, no API key required, official scientific reanalysis data
Cities: Delhi, Mumbai, Hyderabad
Date range: 2023-01-01 to 2025-12-31 (~26,280 hourly obs per city)
Variables: PM2.5, PM10, NO2, SO2, CO, O3, NH3 (bonus: dust, UV index)
"""

import requests
import pandas as pd
import time
import os

# ── Config ────────────────────────────────────────────────────────────────────
BASE_URL   = "https://air-quality-api.open-meteo.com/v1/air-quality"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "airquality")
os.makedirs(OUTPUT_DIR, exist_ok=True)

DATE_FROM = "2023-01-01"
DATE_TO   = "2025-12-31"

CITIES = {
    "Delhi":     {"latitude": 28.6139, "longitude": 77.2090},
    "Mumbai":    {"latitude": 19.0760, "longitude": 72.8777},
    "Hyderabad": {"latitude": 17.3850, "longitude": 78.4867},
}

# All available variables (CAMS hourly)
HOURLY_VARS = [
    "pm2_5",              # Fine particulate matter (µg/m³)
    "pm10",               # Coarse particulate matter (µg/m³)
    "nitrogen_dioxide",   # NO2 (µg/m³)
    "sulphur_dioxide",    # SO2 (µg/m³)
    "carbon_monoxide",    # CO (µg/m³)
    "ozone",              # O3 (µg/m³)
    "ammonia",            # NH3 (µg/m³)  ← was missing from OpenAQ!
    "dust",               # Dust (µg/m³)
    "uv_index",           # UV index
    "european_aqi",       # European AQI (composite score)
    "us_aqi",             # US AQI (composite score)
]

RENAME_MAP = {
    "pm2_5":             "pm25",
    "pm10":              "pm10",
    "nitrogen_dioxide":  "no2",
    "sulphur_dioxide":   "so2",
    "carbon_monoxide":   "co",
    "ozone":             "o3",
    "ammonia":           "nh3",
    "dust":              "dust",
    "uv_index":          "uv_index",
    "european_aqi":      "european_aqi",
    "us_aqi":            "us_aqi",
}

HEADERS = {
    "Accept": "application/json",
    "User-Agent": "AirQualityCapstone/1.0 (research project)"
}

# ── Helpers ───────────────────────────────────────────────────────────────────

def fetch_airquality(city: str, lat: float, lon: float) -> pd.DataFrame:
    """Fetch all hourly air quality data for a city from Open-Meteo CAMS API."""
    params = {
        "latitude":   lat,
        "longitude":  lon,
        "start_date": DATE_FROM,
        "end_date":   DATE_TO,
        "hourly":     ",".join(HOURLY_VARS),
        "timezone":   "Asia/Kolkata",
    }

    print(f"  Fetching air quality for {city} ({lat}, {lon}) ...", end=" ", flush=True)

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

    # Reorder columns: metadata first, then pollutants
    meta_cols = ["datetime_local", "city", "latitude", "longitude"]
    data_cols = list(RENAME_MAP.values())
    df = df[meta_cols + data_cols]

    print(f"{len(df):,} rows")
    return df


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Open-Meteo CAMS Air Quality Download")
    print(f"Source    : Copernicus CAMS via open-meteo.com (free, no key)")
    print(f"Cities    : {', '.join(CITIES.keys())}")
    print(f"Variables : {', '.join(RENAME_MAP.values())}")
    print(f"Date range: {DATE_FROM} to {DATE_TO}")
    print("=" * 60)

    all_frames = []

    for city, coords in CITIES.items():
        print(f"\n[{city}]")
        try:
            df = fetch_airquality(city, coords["latitude"], coords["longitude"])
        except requests.exceptions.RequestException as e:
            print(f"  [!] Failed: {e}")
            continue

        if df.empty:
            continue

        # Per-city stats
        non_null = df[list(RENAME_MAP.values())].notna().sum()
        total    = len(df)
        print(f"  Date range  : {df['datetime_local'].min()} -> {df['datetime_local'].max()}")
        print(f"  Non-null counts:")
        for col, cnt in non_null.items():
            pct = 100 * cnt / total
            print(f"    {col:<18}: {cnt:>6,} / {total:,} ({pct:.1f}%)")

        out_path = os.path.join(OUTPUT_DIR, f"{city.lower()}_airquality.csv")
        df.to_csv(out_path, index=False)
        print(f"  Saved: {out_path}")

        all_frames.append(df)
        time.sleep(1)

    # Combined file
    if all_frames:
        combined = pd.concat(all_frames, ignore_index=True)
        combined_path = os.path.join(OUTPUT_DIR, "all_cities_airquality.csv")
        combined.to_csv(combined_path, index=False)
        print(f"\nCombined file: {combined_path}")
        print(f"Total rows   : {len(combined):,}")
        print(f"Total columns: {combined.shape[1]}")

    print("\nDone. Air quality files saved to:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
