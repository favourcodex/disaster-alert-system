def calculate_disaster_risk(precipitation_mm: float, wind_kmh: float, temp_c: float) -> dict:
    """Calculates a multi-variable disaster risk score (0-100)."""
    # 1. Flood Component (Max 50 points) - 50mm precipitation = max score
    flood_score = min(50.0, (precipitation_mm / 50.0) * 50.0)

    # 2. Wind Component (Max 30 points) - 90 km/h wind speed = max score
    wind_score = min(30.0, (wind_kmh / 90.0) * 30.0)

    # 3. Extreme Heat Component (Max 20 points) - > 40°C = max score
    heat_score = 20.0 if temp_c >= 40.0 else max(0.0, (temp_c - 30.0) * 2.0)

    total_score = round(flood_score + wind_score + heat_score, 2)

    if total_score >= 70.0:
        level = "CRITICAL"
    elif total_score >= 40.0:
        level = "MODERATE"
    else:
        level = "LOW"

    return {
        "risk_score": total_score,
        "risk_level": level,
        "breakdown": {
            "flood": round(flood_score, 2),
            "wind": round(wind_score, 2),
            "heat": round(heat_score, 2),
        },
    }