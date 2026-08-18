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

@app.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    zones = db.query(MonitoredZone).all()
    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={"zones": zones}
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
        risk_score, alert_level = calculate_risk_score(
            weather.get("wind_speed", 0),
            weather.get("precipitation", 0)
        )
        
        if risk_score > 50:
            msg = f"EMERGENCY ALERT: {zone.name} is at {alert_level} risk level (Score: {risk_score}). Take immediate safety precautions."
            if zone.subscriber_email:
                send_email_alert(zone.subscriber_email, f"Disaster Alert: {zone.name}", msg)
            if zone.subscriber_phone:
                send_sms_alert(zone.subscriber_phone, msg)

    return RedirectResponse(url="/", status_code=303)