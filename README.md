# Medicine Heat Map of India

Does the weather in Indian cities stay within "Store below 25 °C / 30 °C"?
Hourly 2025 temperatures for 50 cities, analysed with mean kinetic temperature (MKT) and the Arrhenius equation.

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Files
- `app.py` – the web app
- `heat.py` – MKT and Arrhenius maths
- `fetch_data.py` – downloads the weather data (needs `requests`)
- `city_temps.csv.gz` – the downloaded data

## Limits
Outdoor shade temperatures, not indoor storage. Crossing a limit does not prove a medicine has failed.
Student project, not medical advice. Weather data: Open-Meteo (CC BY 4.0).
