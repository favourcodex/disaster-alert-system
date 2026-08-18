from fastapi import FastAPI, Request, Form, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import MonitoredZone
from app.services.weather_api import fetch_weather_data
from app.services.risk_engine import calculate_risk_score
from app.services.notifier import send_sms_alert, send_email_alert

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sentinel Early-Warning System")
templates = Jinja2Templates(directory="app/templates")

# Temporary in-memory dictionary to store live check results per zone
check_results = {}

@app.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    zones = db.query(MonitoredZone).all()
    
    # Attach latest check results to each zone object if available
    zones_data = []
    for zone in zones:
        result = check_results.get(zone.id, None)
        zones_data.append({
            "zone": zone,
            "result": result
        })
        
    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={"zones_data": zones_data}
    )

@app.post("/zones/add")
def add_zone(
    name: str = Form(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    subscriber_email: str = Form(""),
    subscriber_phone: str = Form(""),
    db: Session = Depends(get_db)
):
    zone = MonitoredZone(
        name=name,
        latitude=latitude,
        longitude=longitude,
        subscriber_email=subscriber_email,
        subscriber_phone=subscriber_phone
    )
    db.add(zone)
    db.commit()
    return RedirectResponse(url="/", status_code=303)

@app.post("/zones/{zone_id}/check")
def check_zone(zone_id: int, db: Session = Depends(get_db)):
    zone = db.query(MonitoredZone).filter(MonitoredZone.id == zone_id).first()
    if zone:
        weather = fetch_weather_data(zone.latitude, zone.longitude)
        wind_speed = weather.get("wind_speed", 0.0)
        precipitation = weather.get("precipitation", 0.0)
        
        risk_score, alert_level = calculate_risk_score(wind_speed, precipitation)
        
        # Store latest result to display on UI
        check_results[zone.id] = {
            "wind_speed": wind_speed,
            "precipitation": precipitation,
            "risk_score": risk_score,
            "alert_level": alert_level
        }
        
        if risk_score > 50:
            msg = f"EMERGENCY ALERT: {zone.name} is at {alert_level} risk level (Score: {risk_score})."
            if zone.subscriber_email:
                send_email_alert(zone.subscriber_email, f"Disaster Alert: {zone.name}", msg)
            if zone.subscriber_phone:
                send_sms_alert(zone.subscriber_phone, msg)

    return RedirectResponse(url="/", status_code=303)