from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime

from .database import engine, Base, get_db
from .models import Zone, WeatherMetric, AlertLog
from .services.weather_api import fetch_weather_data
from .services.risk_engine import calculate_disaster_risk
from .services.notifier import dispatch_alert

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Disaster Early-Warning & Community Alert Platform")
templates = Jinja2Templates(directory="app/templates")

@app.on_event("startup")
def setup_default_zones():
    db = next(get_db())
    if not db.query(Zone).first():
        default_zones = [
            Zone(name="Coastal Zone A", latitude=6.5244, longitude=3.3792),   # Lagos
            Zone(name="River Valley B", latitude=9.0765, longitude=7.3986),   # Abuja
            Zone(name="Mountain Area C", latitude=7.3775, longitude=3.9470),  # Ibadan
        ]
        db.add_all(default_zones)
        db.commit()

@app.get("/", response_class=HTMLResponse)
def read_dashboard(request: Request, db: Session = Depends(get_db)):
    zones = db.query(Zone).all()
    alerts = db.query(AlertLog).order_by(AlertLog.timestamp.desc()).limit(10).all()
    
    # Fix: Pass request as a keyword argument and context as a keyword argument
    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={"zones": zones, "alerts": alerts}
    )

@app.post("/zones/{zone_id}/check")
async def check_zone_status(zone_id: int, db: Session = Depends(get_db)):
    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

    weather_data = await fetch_weather_data(zone.latitude, zone.longitude)
    weather_data["precipitation"] = 85.0  # Simulates heavy rainfall to trigger CRITICAL status

    risk = calculate_disaster_risk(
        weather_data["precipitation"],
        weather_data["wind_speed"],
        weather_data["temperature"]
    )

    metric = WeatherMetric(
        zone_id=zone.id,
        precipitation=weather_data["precipitation"],
        wind_speed=weather_data["wind_speed"],
        temperature=weather_data["temperature"],
        calculated_risk=risk["risk_score"]
    )
    db.add(metric)

    msg = f"Status check complete. Precip: {weather_data['precipitation']}mm, Wind: {weather_data['wind_speed']}km/h, Temp: {weather_data['temperature']}°C."
    alert = AlertLog(
        zone_id=zone.id,
        risk_level=risk["risk_level"],
        risk_score=risk["risk_score"],
        message=msg
    )
    db.add(alert)

    if risk["risk_level"] in ["MODERATE", "CRITICAL"]:
        dispatch_alert(zone.name, risk["risk_level"], risk["risk_score"], msg)

    db.commit()
    return RedirectResponse(url="/", status_code=303)


@app.post("/zones/add")
def add_new_zone(
    name: str = Form(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    db: Session = Depends(get_db)
):
    new_zone = Zone(name=name, latitude=latitude, longitude=longitude)
    db.add(new_zone)
    db.commit()
    return RedirectResponse(url="/", status_code=303)