import httpx

def get_coordinates_by_name(location_name: str):
    """
    Fetches latitude, longitude, and formatted country name using Open-Meteo Geocoding API.
    """
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={location_name}&count=1&language=en&format=json"
    try:
        response = httpx.get(url, timeout=5.0)
        data = response.json()
        if data.get("results"):
            result = data["results"][0]
            return {
                "name": result.get("name"),
                "country": result.get("country", ""),
                "latitude": result.get("latitude"),
                "longitude": result.get("longitude")
            }
    except Exception as e:
        print(f"Geocoding error: {e}")
    return None

def fetch_weather_data(lat: float, lon: float):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    try:
        response = httpx.get(url, timeout=5.0)
        data = response.json()
        current = data.get("current_weather", {})
        return {
            "wind_speed": current.get("windspeed", 0.0),
            "precipitation": 0.0
        }
    except Exception as e:
        print(f"Weather API error: {e}")
        return {"wind_speed": 0.0, "precipitation": 0.0}