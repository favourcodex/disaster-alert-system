from fastapi import FastAPI, Request, Form, Depends, Cookie, Response
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional

from app.database import Base, engine, get_db
from app.models import MonitoredZone
from app.services.weather_api import fetch_weather_data, get_coordinates_by_name
from app.services.risk_engine import calculate_risk_score
from app.services.notifier import send_sms_alert, send_email_alert

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sentinel Enterprise Warning Control")
templates = Jinja2Templates(directory="app/templates")

check_results = {}

def is_authenticated(auth_session: str = Cookie(None)) -> bool:
    return auth_session == "active_session"

@app.get("/login")
def login_page(request: Request, auth_session: str = Cookie(None)):
    if is_authenticated(auth_session):
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse(request=request, name="login.html")

@app.post("/login")
def login_action(response: Response, username: str = Form(...), password: str = Form(...)):
    if username == "admin" and password == "sentinel2026":
        res = RedirectResponse(url="/", status_code=303)
        res.set_cookie(key="auth_session", value="active_session", httponly=True)
        return res
    return RedirectResponse(url="/login?error=invalid", status_code=303)

@app.get("/logout")
def logout():
    res = RedirectResponse(url="/login", status_code=303)
    res.delete_cookie("auth_session")
    return res

@app.get("/")
def dashboard(request: Request, db: Session = Depends(get_db), auth_session: str = Cookie(None)):
    if not is_authenticated(auth_session):
        return RedirectResponse(url="/login", status_code=303)

    zones = db.query(MonitoredZone).all()
    zones_data = []
    active_alerts_count = 0
    
    for zone in zones:
        result = check_results.get(zone.id, None)
        if result and result.get("risk_score", 0) > 50:
            active_alerts_count += 1
            
        zones_data.append({
            "zone": zone,
            "result": result
        })

    stats = {
        "total_zones": len(zones),
        "active_alerts": active_alerts_count,
        "system_status": "OPERATIONAL"
    }
        
    return templates.TemplateResponse(
        request=request, 
        name="dashboard.html", 
        context={"zones_data": zones_data, "stats": stats, "user": "Admin Operator"}
    )

@app.post("/zones/add")
def add_zone(
    name: str = Form(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    subscriber_email: str = Form(""),
    subscriber_phone: str = Form(""),
    db: Session = Depends(get_db),
    auth_session: str = Cookie(None)
):
    if not is_authenticated(auth_session):
        return RedirectResponse(url="/login", status_code=303)

    final_name = name
    final_lat = latitude
    final_lon = longitude

    # Automatic Geocoding if coordinates aren't manually entered
    if final_lat is None or final_lon is None:
        geo_info = get_coordinates_by_name(name)
        if geo_info:
            final_lat = geo_info["latitude"]
            final_lon = geo_info["longitude"]
            if geo_info["country"]:
                final_name = f"{geo_info['name']}, {geo_info['country']}"
        else:
            return RedirectResponse(url="/?error=notfound", status_code=303)

    zone = MonitoredZone(
        name=final_name,
        latitude=final_lat,
        longitude=final_lon,
        subscriber_email=subscriber_email,
        subscriber_phone=subscriber_phone
    )
    db.add(zone)
    db.commit()
    return RedirectResponse(url="/", status_code=303)

@app.post("/zones/{zone_id}/check")
def check_zone(zone_id: int, db: Session = Depends(get_db), auth_session: str = Cookie(None)):
    if not is_authenticated(auth_session):
        return RedirectResponse(url="/login", status_code=303)

    zone = db.query(MonitoredZone).filter(MonitoredZone.id == zone_id).first()
    if zone:
        weather = fetch_weather_data(zone.latitude, zone.longitude)
        wind_speed = weather.get("wind_speed", 0.0)
        precipitation = weather.get("precipitation", 0.0)
        
        risk_score, alert_level = calculate_risk_score(wind_speed, precipitation)
        
        check_results[zone.id] = {
            "wind_speed": wind_speed,
            "precipitation": precipitation,
            "risk_score": risk_score,
            "alert_level": alert_level
        }

    return RedirectResponse(url="/", status_code=303)