"""Today's weather for the greeting, from Open-Meteo (free, no account, no key).

Privacy: this is the only thing FeiFei ever sends over the internet, and it is only a city's coordinates
(London unless the student says "set city <name>"). Nothing about the student or their documents is sent.
If there is no connection she simply skips the weather.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request

DEFAULT_CITY = {"name": "London", "lat": 51.5072, "lon": -0.1276}
TIMEOUT = 4

WMO = {0: "clear", 1: "mostly clear", 2: "partly cloudy", 3: "overcast", 45: "foggy", 48: "foggy",
       51: "light drizzle", 53: "drizzle", 55: "heavy drizzle", 56: "freezing drizzle", 57: "freezing drizzle",
       61: "light rain", 63: "rain", 65: "heavy rain", 66: "freezing rain", 67: "freezing rain",
       71: "light snow", 73: "snow", 75: "heavy snow", 77: "snow grains",
       80: "light showers", 81: "showers", 82: "heavy showers", 85: "snow showers", 86: "snow showers",
       95: "thunderstorms", 96: "thunderstorms with hail", 99: "thunderstorms with hail"}
WET = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}
SNOWY = {71, 73, 75, 77, 85, 86}


def _get(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch(lat: float, lon: float) -> dict:
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon, "timezone": "auto", "forecast_days": 1,
        "current": "temperature_2m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code"})
    return _get("https://api.open-meteo.com/v1/forecast?" + q)


def geocode(name: str) -> dict | None:
    q = urllib.parse.urlencode({"name": name, "count": 1, "language": "en"})
    res = _get("https://geocoding-api.open-meteo.com/v1/search?" + q).get("results") or []
    if not res:
        return None
    r = res[0]
    return {"name": r["name"], "lat": r["latitude"], "lon": r["longitude"]}


def describe(data: dict, city: str) -> str:
    """One short paragraph: conditions, temperatures and a practical tip."""
    cur, day = data["current"], data["daily"]
    code = int(day.get("weather_code", [cur["weather_code"]])[0])
    lo, hi = round(day["temperature_2m_min"][0]), round(day["temperature_2m_max"][0])
    now = round(cur["temperature_2m"])
    rain = day.get("precipitation_probability_max", [None])[0]
    text = f"Today in {city}: {WMO.get(code, 'mixed weather')}, {lo} to {hi}°C (now {now}°C)"
    text += f", {int(rain)}% chance of rain." if rain is not None else "."
    tips = []
    if code in SNOWY:
        tips.append("It may be icy, so take care.")
    elif code in WET or (rain is not None and rain >= 50):
        tips.append("Take an umbrella.")
    if hi <= 5:
        tips.append("Wrap up warm.")
    return " ".join([text] + tips)


def today_text(city: dict | None = None, fetcher=fetch) -> str | None:
    """The sentence for the greeting, or None if the weather can't be reached."""
    city = city or DEFAULT_CITY
    try:
        return describe(fetcher(city["lat"], city["lon"]), city["name"])
    except Exception:
        return None
