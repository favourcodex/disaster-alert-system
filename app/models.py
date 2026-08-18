from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base
from sqlalchemy import Column, Integer, String, Float
from app.database import Base

class Zone(Base):
    __tablename__ = "zones"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    metrics = relationship("WeatherMetric", back_populates="zone")
    alerts = relationship("AlertLog", back_populates="zone")

class WeatherMetric(Base):
    __tablename__ = "weather_metrics"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("zones.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    precipitation = Column(Float, nullable=False)
    wind_speed = Column(Float, nullable=False)
    temperature = Column(Float, nullable=False)
    calculated_risk = Column(Float, nullable=False)

    zone = relationship("Zone", back_populates="metrics")

class AlertLog(Base):
    __tablename__ = "alert_logs"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("zones.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    risk_level = Column(String, nullable=False)
    risk_score = Column(Float, nullable=False)
    message = Column(String, nullable=False)

    zone = relationship("Zone", back_populates="alerts")

class MonitoredZone(Base):
    __tablename__ = "monitored_zones"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    subscriber_email = Column(String, nullable=True)
    subscriber_phone = Column(String, nullable=True)