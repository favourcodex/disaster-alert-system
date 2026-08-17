import httpx

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

async def fetch_weather_data(latitude: float, longitude: float) -> dict:
    """Fetches real-time surface parameters from Open-Meteo."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": ["temperature_2m", "precipitation", "wind_speed_10m"],
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(OPEN_METEO_URL, params=params)
        response.raise_for_status()
        data = response.json()
        current = data.get("current", {})
        return {
            "temperature": current.get("temperature_2m", 0.0),
            "precipitation": current.get("precipitation", 0.0),
            "wind_speed": current.get("wind_speed_10m", 0.0),
        }