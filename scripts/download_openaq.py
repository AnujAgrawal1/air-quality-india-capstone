"""
Download hourly air quality data from OpenAQ API v2
Source: OpenAQ (aggregates official CPCB government station data for India)
Cities: Delhi, Mumbai, Hyderabad
Parameters: PM2.5, PM10, NO2, SO2, CO, O3
Date range: 2022-01-01 to 2023-12-31 (2 full years = ~17,500 hourly obs per city)
"""

import requests
import pandas as pd
import time
import os
import json
from datetime import datetime, timedelta

# ── Config ────────────────────────────────────────────────────────────────────
BASE_URL = "https://api.openaq.org/v2/measurements"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "openaq")
os.makedirs(OUTPUT_DIR, exist_ok=True)

CITIES = {
    "Delhi":     "Delhi",
    "Mumbai":    "Mumbai",
    "Hyderabad": "Hyderabad",
}

PARAMETERS = ["pm25", "pm10", "no2", "so2", "co", "o3"]

# 2 full years — well above 2× the 500-obs minimum
DATE_FROM = "2022-01-01T00:00:00Z"
DATE_TO   = "2023-12-31T23:59:59Z"

# OpenAQ v2 max page size
PAGE_LIMIT = 10000

HEADERS = {
    "Accept": "application/json",
    "User-Agent": "AirQualityCapstone/1.0 (research project)"
}

# ── Helpers ───────────────────────────────────────────────────────────────────

def fetch_page(city: str, parameter: str, date_from: str, date_to: str, page: int) -> dict:
    """Fetch one page of measurements from OpenAQ v2."""
    params = {
        "country":    "IN",
        "city":       city,
        "parameter":  parameter,
        "date_from":  date_from,
        "date_to":    date_to,
        "limit":      PAGE_LIMIT,
        "page":       page,
        "sort":       "asc",
        "order_by":   "datetime",
    }
    resp = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.json()


def download_city_parameter(city: str, parameter: str) -> pd.DataFrame:
    """Download all pages for a city/parameter combination."""
    all_results = []
    page = 1

    print(f"  Fetching {city} / {parameter} ...", end=" ", flush=True)

    while True:
        try:
            data = fetch_page(city, parameter, DATE_FROM, DATE_TO, page)
        except requests.exceptions.RequestException as e:
            print(f"\n    [!] Request error on page {page}: {e}. Retrying in 10s...")
            time.sleep(10)
            continue

        results = data.get("results", [])
        if not results:
            break

        all_results.extend(results)
        found = data.get("meta", {}).get("found", "?")

        # Stop if we've retrieved everything
        if len(all_results) >= int(found if found != "?" else len(all_results)):
            break

        page += 1
        time.sleep(0.5)   # polite rate limiting

    print(f"{len(all_results)} records")

    if not all_results:
        return pd.DataFrame()

    rows = []
    for r in all_results:
        rows.append({
            "datetime_utc": r.get("date", {}).get("utc"),
            "datetime_local": r.get("date", {}).get("local"),
            "city":       city,
            "location":   r.get("location"),
            "parameter":  r.get("parameter"),
            "value":      r.get("value"),
            "unit":       r.get("unit"),
            "latitude":   r.get("coordinates", {}).get("latitude") if r.get("coordinates") else None,
            "longitude":  r.get("coordinates", {}).get("longitude") if r.get("coordinates") else None,
        })

    return pd.DataFrame(rows)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("OpenAQ Air Quality Download")
    print(f"Cities   : {', '.join(CITIES.keys())}")
    print(f"Parameters: {', '.join(PARAMETERS)}")
    print(f"Date range: {DATE_FROM[:10]} to {DATE_TO[:10]}")
    print("=" * 60)

    for city_name, city_query in CITIES.items():
        city_frames = []
        print(f"\n[{city_name}]")

        for param in PARAMETERS:
            df = download_city_parameter(city_query, param)
            if not df.empty:
                city_frames.append(df)
            time.sleep(1)   # pause between parameters

        if not city_frames:
            print(f"  No data retrieved for {city_name}")
            continue

        city_df = pd.concat(city_frames, ignore_index=True)

        # Pivot to wide format: one row per (datetime, location), one col per parameter
        city_df["datetime_utc"] = pd.to_datetime(city_df["datetime_utc"], utc=True)
        city_df = city_df.drop_duplicates(subset=["datetime_utc", "location", "parameter"])

        wide = city_df.pivot_table(
            index=["datetime_utc", "city", "location", "latitude", "longitude"],
            columns="parameter",
            values="value",
            aggfunc="mean"
        ).reset_index()
        wide.columns.name = None

        # Save raw long format and wide format
        out_long = os.path.join(OUTPUT_DIR, f"{city_name.lower()}_aq_long.csv")
        out_wide = os.path.join(OUTPUT_DIR, f"{city_name.lower()}_aq_wide.csv")
        city_df.to_csv(out_long, index=False)
        wide.to_csv(out_wide, index=False)

        print(f"  Saved: {out_wide}")
        print(f"  Shape (wide): {wide.shape[0]} rows x {wide.shape[1]} cols")
        print(f"  Date range  : {wide['datetime_utc'].min()} -> {wide['datetime_utc'].max()}")

    print("\nDone. Raw files saved to:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
