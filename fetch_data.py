"""Download one year of hourly air temperature for Indian cities (Open-Meteo, CC BY 4.0)."""
import time
import pandas as pd
import requests

CITIES = {  # name: (latitude, longitude)
    "Ahmedabad": (23.02, 72.57), "Bengaluru": (12.97, 77.59), "Bhopal": (23.26, 77.41),
    "Bhubaneswar": (20.30, 85.82), "Chandigarh": (30.73, 76.78), "Chennai": (13.08, 80.27),
    "Delhi": (28.61, 77.21), "Guwahati": (26.14, 91.74), "Hazaribagh": (23.99, 85.36),
    "Hyderabad": (17.39, 78.49), "Jaipur": (26.91, 75.79), "Jodhpur": (26.24, 73.02),
    "Kochi": (9.93, 76.27), "Kolkata": (22.57, 88.36), "Lucknow": (26.85, 80.95),
    "Mumbai": (19.08, 72.88), "Nagpur": (21.15, 79.09), "Patna": (25.59, 85.14),
    "Ranchi": (23.34, 85.31), "Shimla": (31.10, 77.17), "Srinagar": (34.08, 74.80),
    "Agartala": (23.83, 91.29), "Amritsar": (31.63, 74.87), "Aurangabad": (19.88, 75.34),
    "Bikaner": (28.02, 73.31), "Coimbatore": (11.02, 76.96), "Dehradun": (30.32, 78.03),
    "Dhanbad": (23.80, 86.43), "Gangtok": (27.33, 88.61), "Gaya": (24.79, 85.00),
    "Imphal": (24.82, 93.94), "Indore": (22.72, 75.86), "Jaisalmer": (26.92, 70.91),
    "Jammu": (32.73, 74.86), "Jamshedpur": (22.80, 86.18), "Kanpur": (26.45, 80.33),
    "Kota": (25.21, 75.86), "Leh": (34.15, 77.58), "Madurai": (9.93, 78.12),
    "Mangaluru": (12.91, 74.86), "Panaji": (15.50, 73.83), "Port Blair": (11.62, 92.73),
    "Puducherry": (11.94, 79.81), "Pune": (18.52, 73.86), "Raipur": (21.25, 81.63),
    "Shillong": (25.58, 91.89), "Surat": (21.17, 72.83), "Thiruvananthapuram": (8.52, 76.94),
    "Varanasi": (25.32, 82.97), "Visakhapatnam": (17.69, 83.22),
}
YEAR = 2025

import os
frames, done = [], set()
if os.path.exists("city_temps.csv.gz"):
    old = pd.read_csv("city_temps.csv.gz")
    old = old[old.city.isin(CITIES)]
    frames.append(old)
    done = set(old.city)
for city, (lat, lon) in CITIES.items():
    if city in done:
        continue
    for attempt in range(6):
        try:
            r = requests.get("https://archive-api.open-meteo.com/v1/archive", params={
                "latitude": lat, "longitude": lon, "hourly": "temperature_2m",
                "start_date": f"{YEAR}-01-01", "end_date": f"{YEAR}-12-31",
                "timezone": "Asia/Kolkata"}, timeout=60)
            r.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 5:
                raise
            time.sleep(15)
    h = r.json()["hourly"]
    frames.append(pd.DataFrame({"time": h["time"], "city": city, "lat": lat, "lon": lon,
                                "temp_c": h["temperature_2m"]}))
    time.sleep(2)

df = pd.concat(frames)
df.to_csv("city_temps.csv.gz", index=False)
print(len(df), "rows,", df.temp_c.isna().sum(), "missing")
