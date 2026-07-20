import time
import httpx
import random
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

API_URL = "http://localhost:3001/api/v1/telemetry/"

def send_event(event_type: str, screen: str, details: dict = None):
    payload = {
        "project_id": 1,
        "type": event_type,
        "screen": screen,
        "details": details or {}
    }
    try:
        res = httpx.post(API_URL, json=payload, timeout=2.0)
        if res.status_code == 201:
            logger.info(f"Ingested event: {event_type} on screen '{screen}'")
        else:
            logger.error(f"Failed to ingest event: {res.status_code} - {res.text}")
    except Exception as e:
        logger.error(f"Error connecting to telemetry ingress: {e}")

def run_simulation():
    logger.info("Starting telemetry simulation daemon...")
    
    # 1. Reset database to start clean
    try:
        httpx.post(f"{API_URL}reset", timeout=2.0)
        logger.info("Telemetry database reset successfully.")
    except Exception as e:
        logger.warning(f"Could not reset telemetry database: {e}")

    # 2. Simulate standard user page views
    logger.info("Simulating active page navigation traffic...")
    
    # Reports screen views (High traffic)
    for _ in range(40):
        send_event("page_view", "Reports")
        # Slow latency bottlenecks (1200ms delay)
        send_event("performance", "Reports", {"latency": random.randint(1100, 1300)})
        
    # Main dashboard card impressions
    for _ in range(50):
        send_event("page_view", "Dashboard")
        send_event("performance", "Dashboard", {"latency": random.randint(10, 45)})
        
    # Legacy Portal (Extremely low traffic - candidate for pruning)
    for _ in range(2):
        send_event("page_view", "LegacyPortal")
        
    # 3. Simulate low CTA conversion / Rage clicks on SubscribeCard
    logger.info("Simulating user CTA impressions & rage clicks...")
    # SubscribeCard CTA impressions
    for _ in range(30):
        send_event("cta_view", "SubscribeCard")
        
    # Only 1 click (low CTR = 1 / 30 = 3.3%)
    send_event("cta_click", "SubscribeCard")
    
    # Simulate user frustration: Rage clicks (fast clicks setting the rage: true detail flag)
    for _ in range(5):
        send_event("click", "SubscribeCard", {"rage": True, "coords": [120, 240]})
        
    # 4. Simulate sporadic JavaScript exceptions
    logger.info("Simulating background UI JS exceptions...")
    send_event("error", "Reports", {"message": "TypeError: Cannot read properties of undefined (reading 'map')", "stack": "Reports.tsx:L73"})
    send_event("error", "LegacyPortal", {"message": "ReferenceError: legacyBuffer is not defined", "stack": "LegacyPortal.tsx:L17"})

    logger.info("Initial simulation batch complete. Platform ready for autonomous evolution!")
    
    # Spin and send periodic dummy views to show active logging
    try:
        while True:
            time.sleep(10)
            send_event("page_view", "Dashboard")
    except KeyboardInterrupt:
        logger.info("Telemetry simulation stopped.")

if __name__ == "__main__":
    run_simulation()
