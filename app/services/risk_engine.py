def calculate_risk_score(wind_speed: float, precipitation: float) -> tuple[float, str]:
    """
    Calculates disaster risk score based on wind speed (km/h) and precipitation (mm).
    Returns (risk_score, alert_level)
    """
    # Wind risk component (max weight ~50)
    wind_risk = min(wind_speed * 1.2, 50)
    
    # Rain risk component (max weight ~50)
    rain_risk = min(precipitation * 2.0, 50)
    
    # Combined score (0 - 100)
    risk_score = round(wind_risk + rain_risk, 1)

    # Determine alert level
    if risk_score >= 75:
        alert_level = "CRITICAL"
    elif risk_score >= 50:
        alert_level = "HIGH"
    elif risk_score >= 25:
        alert_level = "MODERATE"
    else:
        alert_level = "LOW"

    return risk_score, alert_level