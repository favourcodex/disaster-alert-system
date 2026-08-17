import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AlertSystem")

def dispatch_alert(zone_name: str, risk_level: str, risk_score: float, message: str):
    """Handles notification delivery (Console log placeholder for SMS/Email)."""
    alert_banner = f"🚨 [{risk_level} ALERT] Zone: {zone_name} | Score: {risk_score}/100"
    logger.warning("=" * 60)
    logger.warning(alert_banner)
    logger.warning(f"Details: {message}")
    logger.warning("=" * 60)