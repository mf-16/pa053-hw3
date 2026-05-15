import re

import requests

_IATA_RE = re.compile(r"^[A-Za-z]{3}$")
_AIRPORT_URL = "https://airport-data.com/api/ap_info.json"
_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def get_temperature_celsius(iata_code: str) -> float:
    code = iata_code.strip()
    if not _IATA_RE.match(code):
        raise ValueError("invalid IATA code")

    airport_resp = requests.get(
        _AIRPORT_URL, params={"iata": code.upper()}, timeout=15
    )
    airport_resp.raise_for_status()
    airport_data = airport_resp.json()
    if airport_data.get("status") != 200:
        raise LookupError(airport_data.get("error", "airport not found"))

    lat = float(airport_data["latitude"])
    lon = float(airport_data["longitude"])
    if lat == 0.0 and lon == 0.0:
        raise LookupError("airport not found")

    meteo_resp = requests.get(
        _METEO_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m",
        },
        timeout=15,
    )
    meteo_resp.raise_for_status()
    meteo_data = meteo_resp.json()
    return float(meteo_data["current"]["temperature_2m"])
