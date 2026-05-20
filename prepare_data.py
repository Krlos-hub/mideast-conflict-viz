"""
Data preparation script for Middle East Conflicts visualization.
Reads MIDLEEASTCONFLICTS.xlsx and generates aggregated JSON files.
"""

import pandas as pd
import json
import numpy as np
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

EXCEL_PATH = Path("..") / "MIDLEEASTCONFLICTS.xlsx"

# External data: population (millions, ~2023) and GDP per capita (USD, ~2023)
EXTERNAL = {
    "Yemen":        {"population": 34_450_000, "gdp_per_capita": 585},
    "Syria":        {"population": 22_150_000, "gdp_per_capita": 620},
    "Turkey":       {"population": 85_340_000, "gdp_per_capita": 10_674},
    "Iraq":         {"population": 42_160_000, "gdp_per_capita": 5_470},
    "Iran":         {"population": 87_920_000, "gdp_per_capita": 7_030},
    "Palestine":    {"population":  5_370_000, "gdp_per_capita": 3_789},
    "Lebanon":      {"population":  5_490_000, "gdp_per_capita": 4_116},
    "Israel":       {"population":  9_750_000, "gdp_per_capita": 52_170},
    "Bahrain":      {"population":  1_783_000, "gdp_per_capita": 26_561},
    "Jordan":       {"population": 10_200_000, "gdp_per_capita": 4_284},
    "Saudi Arabia": {"population": 35_950_000, "gdp_per_capita": 23_586},
    "Kuwait":       {"population":  4_310_000, "gdp_per_capita": 31_874},
    "United Arab Emirates": {"population": 9_890_000, "gdp_per_capita": 47_706},
    "Qatar":        {"population":  2_695_000, "gdp_per_capita": 65_062},
    "Oman":         {"population":  4_640_000, "gdp_per_capita": 19_466},
    "Indian Ocean": {"population":  None,       "gdp_per_capita": None},
    "Mediterranean Sea": {"population": None,   "gdp_per_capita": None},
}

# Country centroids (lat, lon) for map
CENTROIDS = {
    "Yemen":        [15.55,  48.52],
    "Syria":        [34.80,  38.99],
    "Turkey":       [38.96,  35.24],
    "Iraq":         [33.22,  43.68],
    "Iran":         [32.43,  53.69],
    "Palestine":    [31.95,  35.30],
    "Lebanon":      [33.88,  35.50],
    "Israel":       [31.05,  34.85],
    "Bahrain":      [26.07,  50.55],
    "Jordan":       [30.59,  36.24],
    "Saudi Arabia": [23.89,  45.08],
    "Kuwait":       [29.31,  47.48],
    "United Arab Emirates": [23.42, 53.85],
    "Qatar":        [25.35,  51.18],
    "Oman":         [21.47,  55.97],
    "Indian Ocean": [-10.0,  60.0],
    "Mediterranean Sea": [35.0, 18.0],
}

CORE_COUNTRIES = [
    "Yemen", "Syria", "Iraq", "Palestine", "Iran",
    "Turkey", "Lebanon", "Israel", "Bahrain", "Jordan",
    "Saudi Arabia", "Kuwait", "United Arab Emirates", "Qatar", "Oman"
]

print("Loading Excel file...")
df = pd.read_excel(EXCEL_PATH)
df["WEEK"] = pd.to_datetime(df["WEEK"])
df["YEAR"] = df["WEEK"].dt.year
df["MONTH"] = df["WEEK"].dt.to_period("M").astype(str)

# ---------- 1. Summary stats ----------
total_fat = int(df["FATALITIES"].sum())
total_ev = int(df["EVENTS"].sum())
total_exp = float(df["POPULATION_EXPOSURE"].sum())
year_min = int(df["YEAR"].min())
year_max = int(df["YEAR"].max())
n_countries = df["COUNTRY"].nunique()

summary = {
    "total_fatalities": total_fat,
    "total_events": total_ev,
    "total_population_exposure": round(total_exp),
    "year_min": year_min,
    "year_max": year_max,
    "n_countries": n_countries,
}
(DATA_DIR / "summary_stats.json").write_text(json.dumps(summary, ensure_ascii=False), encoding='utf-8')
print(f"  summary_stats.json: fatalities={total_fat:,}, events={total_ev:,}")

# ---------- 2. By country + year ----------
cy = (
    df.groupby(["COUNTRY", "YEAR"])
    .agg(events=("EVENTS", "sum"), fatalities=("FATALITIES", "sum"),
         population_exposure=("POPULATION_EXPOSURE", "sum"))
    .reset_index()
)
cy["population_exposure"] = cy["population_exposure"].round(0)
records = cy.to_dict(orient="records")
(DATA_DIR / "by_country_year.json").write_text(json.dumps(records, ensure_ascii=False), encoding='utf-8')
print(f"  by_country_year.json → {len(records)} rows")

# ---------- 3. By country + event_type ----------
ce = (
    df.groupby(["COUNTRY", "EVENT_TYPE"])
    .agg(events=("EVENTS", "sum"), fatalities=("FATALITIES", "sum"))
    .reset_index()
)
records = ce.to_dict(orient="records")
(DATA_DIR / "by_country_eventtype.json").write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
print(f"  by_country_eventtype.json → {len(records)} rows")

# ---------- 4. Monthly timeline (all countries) ----------
mt = (
    df.groupby(["MONTH", "COUNTRY"])
    .agg(events=("EVENTS", "sum"), fatalities=("FATALITIES", "sum"))
    .reset_index()
)
records = mt.to_dict(orient="records")
(DATA_DIR / "monthly_timeline.json").write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
print(f"  monthly_timeline.json → {len(records)} rows")

# ---------- 5. Country metrics (aggregated + external data) ----------
country_agg = (
    df.groupby("COUNTRY")
    .agg(
        total_events=("EVENTS", "sum"),
        total_fatalities=("FATALITIES", "sum"),
        total_exposure=("POPULATION_EXPOSURE", "sum"),
        weeks_active=("WEEK", "nunique"),
    )
    .reset_index()
)

metrics = []
for _, row in country_agg.iterrows():
    c = row["COUNTRY"]
    ext = EXTERNAL.get(c, {})
    pop = ext.get("population")
    gdp = ext.get("gdp_per_capita")
    lethality = round(row["total_fatalities"] / row["total_events"], 4) if row["total_events"] > 0 else 0
    events_per_100k = round(row["total_events"] / pop * 100_000, 2) if pop else None
    exposure_ratio = round(row["total_exposure"] / pop, 4) if pop else None

    # Intensity index: normalize fatalities (0-1) + normalize events (0-1), weight 60/40
    metrics.append({
        "country": c,
        "total_events": int(row["total_events"]),
        "total_fatalities": int(row["total_fatalities"]),
        "total_exposure": round(float(row["total_exposure"])),
        "weeks_active": int(row["weeks_active"]),
        "lethality": lethality,
        "events_per_100k": events_per_100k,
        "exposure_ratio": exposure_ratio,
        "population": pop,
        "gdp_per_capita": gdp,
        "lat": CENTROIDS.get(c, [0, 0])[0],
        "lon": CENTROIDS.get(c, [0, 0])[1],
    })

# Add intensity index (normalized)
max_fat = max(m["total_fatalities"] for m in metrics)
max_ev = max(m["total_events"] for m in metrics)
for m in metrics:
    norm_fat = m["total_fatalities"] / max_fat
    norm_ev = m["total_events"] / max_ev
    m["intensity_index"] = round(0.6 * norm_fat + 0.4 * norm_ev, 4)

(DATA_DIR / "country_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False), encoding="utf-8")
print(f"  country_metrics.json → {len(metrics)} countries")

# ---------- 6. Admin1 geo bubbles (top events locations) ----------
admin_agg = (
    df.groupby(["COUNTRY", "ADMIN1", "CENTROID_LATITUDE", "CENTROID_LONGITUDE"])
    .agg(events=("EVENTS", "sum"), fatalities=("FATALITIES", "sum"))
    .reset_index()
    .dropna(subset=["CENTROID_LATITUDE", "CENTROID_LONGITUDE"])
)
admin_agg = admin_agg[admin_agg["COUNTRY"].isin(CORE_COUNTRIES)]
records = admin_agg.rename(columns={
    "CENTROID_LATITUDE": "lat",
    "CENTROID_LONGITUDE": "lon"
}).to_dict(orient="records")
(DATA_DIR / "geo_bubbles.json").write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
print(f"  geo_bubbles.json → {len(records)} admin1 zones")

# ---------- 7. Key events annotations for timeline ----------
key_events = [
    {"date": "2015-03-01", "label": "Arabia Saudí interviene en Yemen", "y_offset": 0.8},
    {"date": "2016-08-01", "label": "ISIS en su punto álgido (Iraq/Siria)", "y_offset": 0.9},
    {"date": "2017-07-01", "label": "Caída de Mosul (ISIS)", "y_offset": 0.95},
    {"date": "2019-10-01", "label": "Al-Baghdadi eliminado", "y_offset": 0.5},
    {"date": "2020-01-01", "label": "Asesinato Soleimani (Irán)", "y_offset": 0.4},
    {"date": "2022-02-01", "label": "Tregua Yemen", "y_offset": 0.3},
    {"date": "2023-10-01", "label": "Ataque Hamas – inicio guerra Gaza", "y_offset": 0.85},
    {"date": "2024-09-01", "label": "Israel ataca Líbano", "y_offset": 0.6},
]
(DATA_DIR / "key_events.json").write_text(json.dumps(key_events, ensure_ascii=False), encoding="utf-8")
print(f"  key_events.json → {len(key_events)} annotations")

print("\nAll data files generated successfully.")
