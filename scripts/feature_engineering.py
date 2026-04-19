"""
Feature Engineering Pipeline
=============================
Merges air quality + weather data and builds all 36 features for the capstone model.

Features built:
  - Target          : indian_aqi, aqi_spike (binary)
  - Pollutants      : pm25, pm10, no2, so2, co, o3, dust, uv_index
  - Meteorological  : temperature, humidity, wind_speed, wind_direction,
                      rainfall, pressure, solar_radiation, cloud_cover
  - Time-based      : hour, day_of_week, month, season, is_weekend, is_night
  - Lag features    : aqi_lag_1, aqi_lag_3, aqi_lag_6, aqi_lag_12,
                      pm25_lag_1, pm25_lag_3
  - Rolling means   : aqi_roll_3, aqi_roll_6, aqi_roll_12, aqi_roll_24,
                      pm25_roll_6, pm25_roll_24
  - AQI delta       : aqi_delta_1h, aqi_delta_3h, aqi_delta_6h
  - Festival        : festival_flag, festival_name
  - Crop/Industry   : crop_burning_season, sugar_crushing_season,
                      brick_kiln_season, monsoon_suppression,
                      thermal_plant_proximity, industrial_zone_score
  - AQI sub-indices : aqi_sub_pm25, aqi_sub_pm10, aqi_sub_no2,
                      aqi_sub_so2, aqi_sub_co, aqi_sub_o3
"""

import pandas as pd
import numpy as np
import holidays
import os
from datetime import date, timedelta

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR  = os.path.join(os.path.dirname(__file__), "..")
AQ_PATH   = os.path.join(BASE_DIR, "data", "raw", "airquality", "all_cities_airquality.csv")
WX_PATH   = os.path.join(BASE_DIR, "data", "raw", "weather",    "all_cities_weather.csv")
OUT_DIR   = os.path.join(BASE_DIR, "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)


# ══════════════════════════════════════════════════════════════════════════════
# 1. INDIAN AQI CALCULATION  (CPCB sub-index method)
# ══════════════════════════════════════════════════════════════════════════════

# Breakpoints: (C_lo, C_hi, AQI_lo, AQI_hi)
AQI_BREAKPOINTS = {
    # PM2.5 µg/m³  (24-h average)
    "pm25": [
        (0,   30,  0,   50),
        (31,  60,  51,  100),
        (61,  90,  101, 200),
        (91,  120, 201, 300),
        (121, 250, 301, 400),
        (251, 380, 401, 500),
    ],
    # PM10 µg/m³  (24-h average)
    "pm10": [
        (0,   50,  0,   50),
        (51,  100, 51,  100),
        (101, 250, 101, 200),
        (251, 350, 201, 300),
        (351, 430, 301, 400),
        (431, 600, 401, 500),
    ],
    # NO2 µg/m³  (24-h average)
    "no2": [
        (0,   40,  0,   50),
        (41,  80,  51,  100),
        (81,  180, 101, 200),
        (181, 280, 201, 300),
        (281, 400, 301, 400),
        (401, 800, 401, 500),
    ],
    # SO2 µg/m³  (24-h average)
    "so2": [
        (0,   40,   0,   50),
        (41,  80,   51,  100),
        (81,  380,  101, 200),
        (381, 800,  201, 300),
        (801, 1600, 301, 400),
        (1601,2400, 401, 500),
    ],
    # CO mg/m³  (8-h average) — CAMS provides µg/m³, divide by 1000
    "co_mg": [
        (0,    1.0,  0,   50),
        (1.1,  2.0,  51,  100),
        (2.1,  10.0, 101, 200),
        (10.1, 17.0, 201, 300),
        (17.1, 34.0, 301, 400),
        (34.1, 45.0, 401, 500),
    ],
    # O3 µg/m³  (8-h average)
    "o3": [
        (0,   50,  0,   50),
        (51,  100, 51,  100),
        (101, 168, 101, 200),
        (169, 208, 201, 300),
        (209, 748, 301, 400),
        (749, 1000,401, 500),
    ],
}


def compute_sub_index(value: float, breakpoints: list) -> float:
    """Linear interpolation within the matching AQI breakpoint band."""
    if pd.isna(value) or value < 0:
        return np.nan
    for (c_lo, c_hi, aqi_lo, aqi_hi) in breakpoints:
        if c_lo <= value <= c_hi:
            return round(
                ((aqi_hi - aqi_lo) / (c_hi - c_lo)) * (value - c_lo) + aqi_lo, 2
            )
    # Beyond highest breakpoint → cap at 500
    return 500.0


def add_indian_aqi(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute Indian AQI using CPCB sub-index method.
    Uses rolling averages as required by the standard:
      PM2.5, PM10, NO2, SO2 → 24-h rolling average
      CO, O3               → 8-h rolling average
    Groups by city so rolling windows don't bleed across cities.
    """
    result_frames = []
    for city, grp in df.groupby("city"):
        grp = grp.sort_values("datetime_local").copy()

        # Rolling averages
        grp["pm25_24h"] = grp["pm25"].rolling(24, min_periods=1).mean()
        grp["pm10_24h"] = grp["pm10"].rolling(24, min_periods=1).mean()
        grp["no2_24h"]  = grp["no2"].rolling(24,  min_periods=1).mean()
        grp["so2_24h"]  = grp["so2"].rolling(24,  min_periods=1).mean()
        grp["co_8h"]    = (grp["co"] / 1000).rolling(8, min_periods=1).mean()   # µg→mg
        grp["o3_8h"]    = grp["o3"].rolling(8,   min_periods=1).mean()

        # Sub-indices
        grp["aqi_sub_pm25"] = grp["pm25_24h"].apply(lambda x: compute_sub_index(x, AQI_BREAKPOINTS["pm25"]))
        grp["aqi_sub_pm10"] = grp["pm10_24h"].apply(lambda x: compute_sub_index(x, AQI_BREAKPOINTS["pm10"]))
        grp["aqi_sub_no2"]  = grp["no2_24h"].apply( lambda x: compute_sub_index(x, AQI_BREAKPOINTS["no2"]))
        grp["aqi_sub_so2"]  = grp["so2_24h"].apply( lambda x: compute_sub_index(x, AQI_BREAKPOINTS["so2"]))
        grp["aqi_sub_co"]   = grp["co_8h"].apply(   lambda x: compute_sub_index(x, AQI_BREAKPOINTS["co_mg"]))
        grp["aqi_sub_o3"]   = grp["o3_8h"].apply(   lambda x: compute_sub_index(x, AQI_BREAKPOINTS["o3"]))

        # Final Indian AQI = max sub-index
        sub_cols = ["aqi_sub_pm25","aqi_sub_pm10","aqi_sub_no2",
                    "aqi_sub_so2","aqi_sub_co","aqi_sub_o3"]
        grp["indian_aqi"] = grp[sub_cols].max(axis=1).round(1)

        # Drop intermediate rolling columns
        grp = grp.drop(columns=["pm25_24h","pm10_24h","no2_24h","so2_24h","co_8h","o3_8h"])
        result_frames.append(grp)

    return pd.concat(result_frames).sort_values(["city","datetime_local"]).reset_index(drop=True)


# ══════════════════════════════════════════════════════════════════════════════
# 2. AQI SPIKE FLAG
# ══════════════════════════════════════════════════════════════════════════════

def add_aqi_spike(df: pd.DataFrame, threshold: int = 200, delta_threshold: int = 50) -> pd.DataFrame:
    """
    aqi_spike = 1 if:
      - indian_aqi > threshold (200 = Poor category in CPCB scale), OR
      - AQI rose by > delta_threshold in the last 6 hours (sudden spike)
    """
    result_frames = []
    for city, grp in df.groupby("city"):
        grp = grp.sort_values("datetime_local").copy()
        grp["aqi_delta_6h"] = grp["indian_aqi"].diff(6)
        grp["aqi_spike"] = (
            (grp["indian_aqi"] > threshold) |
            (grp["aqi_delta_6h"] > delta_threshold)
        ).astype(int)
        result_frames.append(grp)
    return pd.concat(result_frames).sort_values(["city","datetime_local"]).reset_index(drop=True)


# ══════════════════════════════════════════════════════════════════════════════
# 3. TIME-BASED FEATURES
# ══════════════════════════════════════════════════════════════════════════════

SEASON_MAP = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3:  "Summer", 4: "Summer", 5: "Summer",
    6:  "Monsoon",7: "Monsoon",8: "Monsoon", 9: "Monsoon",
    10: "Post-Monsoon", 11: "Post-Monsoon",
}

def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    dt = df["datetime_local"]
    df["hour"]        = dt.dt.hour
    df["day_of_week"] = dt.dt.dayofweek          # 0=Mon, 6=Sun
    df["day_name"]    = dt.dt.day_name()
    df["month"]       = dt.dt.month
    df["year"]        = dt.dt.year
    df["season"]      = df["month"].map(SEASON_MAP)
    df["is_weekend"]  = (df["day_of_week"] >= 5).astype(int)
    df["is_night"]    = ((df["hour"] < 6) | (df["hour"] >= 22)).astype(int)
    # Rush hour proxy for traffic (7-10am, 5-9pm on weekdays)
    df["is_rush_hour"] = (
        (~df["is_weekend"].astype(bool)) &
        (((df["hour"] >= 7) & (df["hour"] <= 10)) |
         ((df["hour"] >= 17) & (df["hour"] <= 21)))
    ).astype(int)
    return df


# ══════════════════════════════════════════════════════════════════════════════
# 4. LAG & ROLLING FEATURES
# ══════════════════════════════════════════════════════════════════════════════

def add_lag_rolling(df: pd.DataFrame) -> pd.DataFrame:
    result_frames = []
    for city, grp in df.groupby("city"):
        grp = grp.sort_values("datetime_local").copy()

        # AQI lags
        for h in [1, 3, 6, 12]:
            grp[f"aqi_lag_{h}"] = grp["indian_aqi"].shift(h)

        # PM2.5 lags
        for h in [1, 3]:
            grp[f"pm25_lag_{h}"] = grp["pm25"].shift(h)

        # AQI delta from lags
        grp["aqi_delta_1h"] = grp["indian_aqi"] - grp["aqi_lag_1"]
        grp["aqi_delta_3h"] = grp["indian_aqi"] - grp["aqi_lag_3"]

        # AQI rolling means
        for w in [3, 6, 12, 24]:
            grp[f"aqi_roll_{w}"] = grp["indian_aqi"].rolling(w, min_periods=1).mean().round(2)

        # PM2.5 rolling means
        grp["pm25_roll_6"]  = grp["pm25"].rolling(6,  min_periods=1).mean().round(2)
        grp["pm25_roll_24"] = grp["pm25"].rolling(24, min_periods=1).mean().round(2)

        result_frames.append(grp)
    return pd.concat(result_frames).sort_values(["city","datetime_local"]).reset_index(drop=True)


# ══════════════════════════════════════════════════════════════════════════════
# 5. FESTIVAL FLAG
# ══════════════════════════════════════════════════════════════════════════════

# Indian public holidays (from `holidays` library) + major festivals not in govt list
EXTRA_FESTIVALS = {
    # Diwali (main night — fireworks cause extreme PM spike)
    date(2023, 11, 12): "Diwali",
    date(2024, 11,  1): "Diwali",
    date(2025, 10, 20): "Diwali",
    # Holi (colours + bonfires)
    date(2023,  3,  8): "Holi",
    date(2024,  3, 25): "Holi",
    date(2025,  3, 14): "Holi",
    # Dussehra (effigy burning)
    date(2023, 10, 24): "Dussehra",
    date(2024, 10, 12): "Dussehra",
    date(2025, 10,  2): "Dussehra",
    # Chhath Puja (outdoor fires)
    date(2023, 11, 19): "Chhath_Puja",
    date(2024, 11,  7): "Chhath_Puja",
    date(2025, 10, 28): "Chhath_Puja",
    # Guru Nanak Jayanti (processions)
    date(2023, 11, 27): "Guru_Nanak_Jayanti",
    date(2024, 11, 15): "Guru_Nanak_Jayanti",
    date(2025, 11,  5): "Guru_Nanak_Jayanti",
    # New Year's Eve (fireworks)
    date(2023, 12, 31): "New_Year_Eve",
    date(2024, 12, 31): "New_Year_Eve",
    date(2025, 12, 31): "New_Year_Eve",
    # Eid-ul-Fitr
    date(2023,  4, 22): "Eid_ul_Fitr",
    date(2024,  4, 10): "Eid_ul_Fitr",
    date(2025,  3, 31): "Eid_ul_Fitr",
    # Eid-ul-Adha
    date(2023,  6, 29): "Eid_ul_Adha",
    date(2024,  6, 17): "Eid_ul_Adha",
    date(2025,  6,  7): "Eid_ul_Adha",
    # Ganesh Chaturthi (Mumbai especially — idol immersion)
    date(2023,  9, 19): "Ganesh_Chaturthi",
    date(2024,  9,  7): "Ganesh_Chaturthi",
    date(2025,  8, 27): "Ganesh_Chaturthi",
}

# ±1 day window: festivals affect air quality the day before (preparation) and after
FESTIVAL_WINDOW_DAYS = 1


def build_festival_dates(years: list) -> dict:
    """Build combined dict of {date: name} from govt holidays + extra festivals."""
    festival_map = {}

    # Indian public holidays from library
    for year in years:
        for d, name in holidays.India(years=year).items():
            festival_map[d] = name.replace(" ","_")

    # Extra festivals
    festival_map.update(EXTRA_FESTIVALS)

    # Expand ± window
    expanded = {}
    for d, name in festival_map.items():
        for offset in range(-FESTIVAL_WINDOW_DAYS, FESTIVAL_WINDOW_DAYS + 1):
            exp_d = d + timedelta(days=offset)
            if exp_d not in expanded:   # don't overwrite main day
                expanded[exp_d] = name if offset == 0 else f"{name}_adj"
            else:
                expanded[exp_d] = expanded[exp_d]   # keep existing

    return expanded


def add_festival_flag(df: pd.DataFrame) -> pd.DataFrame:
    years = df["datetime_local"].dt.year.unique().tolist()
    festival_map = build_festival_dates(years)

    df["date_only"] = df["datetime_local"].dt.date
    df["festival_name"] = df["date_only"].map(festival_map).fillna("None")
    df["festival_flag"] = (df["festival_name"] != "None").astype(int)
    df = df.drop(columns=["date_only"])
    return df


# ══════════════════════════════════════════════════════════════════════════════
# 6. SEASONAL INDUSTRY FLAGS
# ══════════════════════════════════════════════════════════════════════════════

# Sugar crushing seasons vary by city (state)
SUGAR_SEASONS = {
    "Delhi":     {"start_month": 10, "start_day": 1,  "end_month": 3, "end_day": 31},
    "Mumbai":    {"start_month": 11, "start_day": 1,  "end_month": 4, "end_day": 30},
    "Hyderabad": {"start_month": 11, "start_day": 1,  "end_month": 3, "end_day": 31},
}


def is_in_season(month: int, day: int, s_month: int, s_day: int, e_month: int, e_day: int) -> bool:
    """Check if (month, day) falls in a season that may wrap around year-end."""
    from_d = (s_month, s_day)
    to_d   = (e_month, e_day)
    curr   = (month, day)
    if from_d <= to_d:
        return from_d <= curr <= to_d
    else:  # wraps Dec→Jan
        return curr >= from_d or curr <= to_d


def add_industry_flags(df: pd.DataFrame) -> pd.DataFrame:
    month = df["datetime_local"].dt.month
    day   = df["datetime_local"].dt.day

    # Crop burning: Oct 15 – Nov 30 (Punjab/Haryana stubble burning → mainly hits Delhi)
    df["crop_burning_season"] = (
        ((month == 10) & (day >= 15)) |
        (month == 11)
    ).astype(int)

    # Brick kiln season: Feb 1 – Jun 30
    df["brick_kiln_season"] = (
        (month >= 2) & (month <= 6)
    ).astype(int)

    # Monsoon suppression: Jun 15 – Sep 30
    # Rain washes pollutants; AQI typically low; important negative indicator
    df["monsoon_suppression"] = (
        ((month == 6) & (day >= 15)) |
        (month.isin([7, 8, 9]))
    ).astype(int)

    # Sugar crushing: city-specific
    def sugar_flag(row):
        city = row["city"]
        s = SUGAR_SEASONS.get(city, None)
        if s is None:
            return 0
        return int(is_in_season(
            row["datetime_local"].month, row["datetime_local"].day,
            s["start_month"], s["start_day"],
            s["end_month"],   s["end_day"]
        ))

    df["sugar_crushing_season"] = df.apply(sugar_flag, axis=1)

    # ── Static per-city industrial features ────────────────────────────────
    # thermal_plant_proximity: 0-2 score based on proximity to coal/gas plants
    #   Delhi=2 (Badarpur, Rajghat, NTPC Dadri nearby)
    #   Hyderabad=1 (TSGENCO Kothagudem ~200km, Ramagundam)
    #   Mumbai=1 (Trombay TATA/Adani, Uran gas)
    THERMAL = {"Delhi": 2, "Hyderabad": 1, "Mumbai": 1}
    df["thermal_plant_proximity"] = df["city"].map(THERMAL)

    # industrial_zone_score: 0-3 composite (pharma/petrochem/steel/mining)
    #   Hyderabad=3 (pharma capital — Genome Valley, granite/mining)
    #   Mumbai=2 (petrochemical — Trombay, JNPT port, textile)
    #   Delhi=1 (mixed — auto, light manufacturing, printing)
    INDUSTRIAL = {"Hyderabad": 3, "Mumbai": 2, "Delhi": 1}
    df["industrial_zone_score"] = df["city"].map(INDUSTRIAL)

    return df


# ══════════════════════════════════════════════════════════════════════════════
# 7. MAIN PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

def main():
    print("=" * 65)
    print("Feature Engineering Pipeline")
    print("=" * 65)

    # ── Load ──────────────────────────────────────────────────────────────
    print("\n[1/7] Loading raw data...")
    aq = pd.read_csv(AQ_PATH, parse_dates=["datetime_local"])
    wx = pd.read_csv(WX_PATH, parse_dates=["datetime_local"])
    print(f"  Air quality : {len(aq):,} rows")
    print(f"  Weather     : {len(wx):,} rows")

    # ── Merge ─────────────────────────────────────────────────────────────
    print("\n[2/7] Merging air quality + weather on (datetime_local, city)...")
    # Both datasets share same datetime_local and city — inner join
    df = pd.merge(
        aq.drop(columns=["latitude","longitude","nh3","european_aqi","us_aqi"]),
        wx.drop(columns=["latitude","longitude","apparent_temperature"]),
        on=["datetime_local","city"],
        how="inner"
    )
    print(f"  Merged shape: {df.shape[0]:,} rows x {df.shape[1]} cols")

    # ── Indian AQI ────────────────────────────────────────────────────────
    print("\n[3/7] Computing Indian AQI (CPCB sub-index method)...")
    df = add_indian_aqi(df)
    aqi_stats = df.groupby("city")["indian_aqi"].describe()[["min","mean","max"]]
    print(f"  AQI stats by city:\n{aqi_stats.to_string()}")

    # ── AQI Spike flag ────────────────────────────────────────────────────
    print("\n[4/7] Adding AQI spike flag (threshold=200, delta=50 in 6h)...")
    df = add_aqi_spike(df, threshold=200, delta_threshold=50)
    spike_pct = df.groupby("city")["aqi_spike"].mean() * 100
    print(f"  Spike % by city:\n{spike_pct.round(1).to_string()}")

    # ── Time features ─────────────────────────────────────────────────────
    print("\n[5/7] Adding time-based features...")
    df = add_time_features(df)
    print(f"  Seasons: {df['season'].unique().tolist()}")
    print(f"  Rush hour rows: {df['is_rush_hour'].sum():,}")

    # ── Lag & Rolling ─────────────────────────────────────────────────────
    print("\n[6/7] Adding lag & rolling features...")
    df = add_lag_rolling(df)
    lag_null = df[["aqi_lag_1","aqi_lag_6","aqi_roll_24"]].isna().sum()
    print(f"  NaN from lag/roll (expected at series start): {lag_null.to_dict()}")

    # ── Festival + Industry flags ──────────────────────────────────────────
    print("\n[7/7] Adding festival + seasonal industry flags...")
    df = add_festival_flag(df)
    df = add_industry_flags(df)

    # Festival summary
    fest = df[df["festival_flag"]==1].groupby("festival_name").size().sort_values(ascending=False)
    print(f"  Festival-flagged hours: {df['festival_flag'].sum():,}")
    print(f"  Top festivals:\n{fest.head(10).to_string()}")

    # Industry flags
    for col in ["crop_burning_season","brick_kiln_season","sugar_crushing_season",
                "monsoon_suppression"]:
        pct = 100 * df.groupby("city")[col].mean()
        print(f"  {col}: {pct.round(1).to_dict()}")

    # ── Save ──────────────────────────────────────────────────────────────
    out_path = os.path.join(OUT_DIR, "features_all_cities.csv")
    df.to_csv(out_path, index=False)

    print("\n" + "=" * 65)
    print("FEATURE ENGINEERING COMPLETE")
    print("=" * 65)
    print(f"  Output file  : {out_path}")
    print(f"  Total rows   : {len(df):,}")
    print(f"  Total columns: {df.shape[1]}")
    print(f"\n  Final feature list:")
    for i, col in enumerate(df.columns, 1):
        print(f"    {i:>2}. {col}")

    # Per-city row count
    print(f"\n  Rows per city:")
    print(df.groupby("city").size().to_string())

    # Overall spike balance
    print(f"\n  Overall AQI spike balance:")
    print(df["aqi_spike"].value_counts(normalize=True).mul(100).round(1).to_string())


if __name__ == "__main__":
    main()
