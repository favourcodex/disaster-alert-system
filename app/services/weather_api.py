import httpx

def fetch_weather_data(latitude: float, longitude: float) -> dict:
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=wind_speed_10m,precipitation"
    
    try:
        response = httpx.get(url, timeout=5.0)
        if response.status_code == 200:
            data = response.json()
            current = data.get("current", {})
            return {
                "wind_speed": current.get("wind_speed_10m", 0.0),
                "precipitation": current.get("precipitation", 0.0)
            }
    except Exception as e:
        print(f"Error fetching weather data: {e}")

    return {"wind_speed": 0.0, "precipitation": 0.0}