import requests
import time
import random
import sys

API_URL = "http://localhost:3001/api/v1/telemetry/"

def send_event(event_type, screen, details=None):
    payload = {
        "project_id": 1,
        "type": event_type,
        "screen": screen,
        "details": details or {}
    }
    try:
        res = requests.post(API_URL, json=payload)
        if res.status_code == 201:
            print(f"[SENT] {event_type.upper()} for {screen} -> Success")
        else:
            print(f"[ERROR] Failed to send {event_type.upper()} for {screen}: {res.status_code}")
    except Exception as e:
        print(f"[CONNECTION ERROR] Ensure FastAPI server is running on port 3001: {e}")

def run_simulation():
    print("Starting simulated user journey telemetry log stream...")
    
    # 1. Simulate standard navigation flows
    screens = ["Dashboard", "Settings", "Dashboard", "Settings"]
    for s in screens:
        send_event("page_view", s)
        time.sleep(0.1)

    # 2. User visits the unoptimized Reports page and encounters a slow query loading screen
    send_event("page_view", "Reports")
    # Log high query rendering latency (1200ms)
    send_event("performance", "Reports", {"latency": 1200, "cached": False})
    
    # 3. User gets frustrated by the slow load and rage clicks the screen spinner area
    print("Simulating user frustration / rage clicks on Reports page...")
    for _ in range(5):
        send_event("click", "Reports", {"x": 420, "y": 300, "rage": True, "target": "loading-spinner"})
        time.sleep(0.05)

    # 4. Trigger simulated UI javascript exception crash
    print("Simulating Javascript frontend script exception...")
    send_event("error", "Reports", {
        "error_name": "TypeError",
        "message": "Cannot read properties of undefined (reading 'map')",
        "stack": "TypeError: Cannot read properties of undefined (reading 'map')\n  at Reports.tsx:32:18\n  at commitHookEffectListMount (react-dom.development.js:23150:26)"
    })

    # 5. User visits the LegacyPortal (which has low engagement overall)
    send_event("page_view", "LegacyPortal")
    time.sleep(0.1)
    
    # 6. Subscribe card banner impressions vs interactions
    # 8 views, 1 click (gives a CTR of 12.5% for basic CTA)
    print("Simulating CTA views and click conversion parameters...")
    for i in range(8):
        send_event("cta_view", "SubscribeCard")
        time.sleep(0.05)
    
    # Send one click to CTA
    send_event("cta_click", "SubscribeCard")

    print("\nTelemetry generation complete! DB populated with behavior datasets.")

if __name__ == "__main__":
    run_simulation()
