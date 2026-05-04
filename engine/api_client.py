
import requests
import streamlit as st

@st.cache_data(ttl=86400)
def geocode_location(location: str):
    if not location or not location.strip():
        return None
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": location, "count": 1, "language": "en", "format": "json"}
    try:
        res = requests.get(url, params=params, timeout=12)
        res.raise_for_status()
        data = res.json()
        results = data.get("results", [])
        if not results:
            return None
        r = results[0]
        return {
            "name": r.get("name"),
            "admin1": r.get("admin1"),
            "country": r.get("country"),
            "latitude": r.get("latitude"),
            "longitude": r.get("longitude"),
        }
    except Exception:
        return None

@st.cache_data(ttl=21600)
def fetch_weather(latitude: float, longitude: float):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": ["temperature_2m_max", "precipitation_sum"],
        "forecast_days": 7,
        "timezone": "auto",
    }
    try:
        res = requests.get(url, params=params, timeout=12)
        res.raise_for_status()
        data = res.json().get("daily", {})
        rain_values = data.get("precipitation_sum", []) or []
        temp_values = data.get("temperature_2m_max", []) or []
        rain = sum([x or 0 for x in rain_values])
        temp = sum([x or 0 for x in temp_values]) / max(len(temp_values), 1)
        return {"rainfall": round(rain, 2), "temperature": round(temp, 2)}
    except Exception:
        return {"rainfall": 0.0, "temperature": 30.0}

@st.cache_data(ttl=86400)
def fetch_soil_ph(latitude: float, longitude: float):
    url = "https://rest.isric.org/soilgrids/v2.0/properties/query"
    params = {
        "lat": latitude,
        "lon": longitude,
        "property": "phh2o",
        "depth": "0-5cm",
        "value": "mean",
    }
    try:
        res = requests.get(url, params=params, timeout=18)
        res.raise_for_status()
        data = res.json()
        mean = data["properties"]["layers"][0]["depths"][0]["values"]["mean"]
        return round(mean / 10, 2)
    except Exception:
        return None

def get_site_data(location: str):
    loc = geocode_location(location)
    if not loc:
        return {
            "found": False,
            "location_name": location or "Unknown",
            "latitude": None,
            "longitude": None,
            "rainfall": 0.0,
            "temperature": 30.0,
            "api_soil_ph": None,
        }
    weather = fetch_weather(loc["latitude"], loc["longitude"])
    api_soil_ph = fetch_soil_ph(loc["latitude"], loc["longitude"])
    return {
        "found": True,
        "location_name": ", ".join([x for x in [loc.get("name"), loc.get("admin1"), loc.get("country")] if x]),
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
        "rainfall": weather["rainfall"],
        "temperature": weather["temperature"],
        "api_soil_ph": api_soil_ph,
    }
