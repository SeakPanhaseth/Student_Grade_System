"""
weather_service.py

Fetches live weather data from Open-Meteo (free, no API key required).

Two calls are needed:
    1. Geocoding API -- turns a city name into latitude/longitude
    2. Forecast API  -- turns latitude/longitude into current weather

Demonstrates:
    - requests library (HTTP GET calls)
    - Parsing a JSON API response
    - Exception handling for network errors (timeout, no internet,
      city not found) so a failed API call never crashes the app
    - datetime for the "as of" timestamp
"""

from datetime import datetime
from typing import Optional

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO weather codes -> plain-English description (used by Open-Meteo).
# Only the common ones are listed; anything unmapped falls back to "Unknown".
WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
}


class WeatherServiceError(Exception):
    """Raised when the city can't be found or the API can't be reached."""
    pass


def _geocode_city(city: str) -> tuple:
    """Turns a city name into (latitude, longitude, resolved_name)."""
    try:
        response = requests.get(
            GEOCODING_URL, params={"name": city, "count": 1}, timeout=10
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        raise WeatherServiceError(f"Could not reach geocoding service: {e}")

    results = data.get("results")
    if not results:
        raise WeatherServiceError(f"City '{city}' not found.")

    match = results[0]
    return match["latitude"], match["longitude"], match.get("name", city)


def get_weather_by_city(city: str) -> dict:
    """
    Public function used by main.py. Takes a city name, returns a dict
    with everything the menu needs to display.
    """
    lat, lon, resolved_name = _geocode_city(city)
    return get_weather_by_coordinates(lat, lon, display_name=resolved_name)


def get_weather_by_coordinates(
    latitude: float, longitude: float, display_name: Optional[str] = None
) -> dict:
    try:
        response = requests.get(
            FORECAST_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        raise WeatherServiceError(f"Could not reach weather service: {e}")

    current = data.get("current")
    if current is None:
        raise WeatherServiceError("Weather service returned an unexpected response.")

    code = current.get("weather_code")
    condition = WEATHER_CODES.get(code, "Unknown")

    return {
        "city": display_name or f"({latitude}, {longitude})",
        "temperature_c": current.get("temperature_2m"),
        "humidity_percent": current.get("relative_humidity_2m"),
        "wind_speed_kmh": current.get("wind_speed_10m"),
        "condition": condition,
        "as_of": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
