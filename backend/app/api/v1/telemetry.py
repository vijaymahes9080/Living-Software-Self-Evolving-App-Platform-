from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import datetime
import uuid

from backend.app.core.database import get_db
from backend.app.models.schemas import TelemetryEvent, Project

router = APIRouter()

# Schema for Telemetry input validation
from pydantic import BaseModel

class TelemetryEventCreate(BaseModel):
    project_id: int = 1
    type: str  # click, hover, page_view, performance, error
    screen: str
    details: Dict[str, Any] = {}

class TelemetryEventResponse(BaseModel):
    id: str
    project_id: int
    timestamp: datetime.datetime
    type: str
    screen: str
    details: Dict[str, Any]

    class Config:
        from_attributes = True

@router.post("/", response_model=TelemetryEventResponse, status_code=status.HTTP_201_CREATED)
def create_telemetry_event(event_in: TelemetryEventCreate, db: Session = Depends(get_db)):
    # Validate project exists
    project = db.query(Project).filter(Project.id == event_in.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    new_event = TelemetryEvent(
        id="tel_" + str(uuid.uuid4())[:8],
        project_id=event_in.project_id,
        type=event_in.type,
        screen=event_in.screen,
        details=event_in.details,
        timestamp=datetime.datetime.utcnow()
    )
    
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event

@router.get("/", response_model=List[TelemetryEventResponse])
def read_telemetry_events(limit: int = 100, db: Session = Depends(get_db)):
    events = db.query(TelemetryEvent).order_by(TelemetryEvent.timestamp.desc()).limit(limit).all()
    return events

@router.post("/reset")
def reset_telemetry_events(db: Session = Depends(get_db)):
    db.query(TelemetryEvent).delete()
    db.commit()
    return {"message": "Telemetry database reset successful"}

class TelemetryChaosCreate(BaseModel):
    scenario: str
    screen: str = None

@router.post("/chaos")
def inject_telemetry_chaos(chaos: TelemetryChaosCreate, db: Session = Depends(get_db)):
    # Verify project 1 exists
    project = db.query(Project).filter(Project.id == 1).first()
    if not project:
        project = Project(id=1, name="Living Software Platform Project", repo_path=".")
        db.add(project)
        db.commit()

    import random
    events_to_add = []
    now = datetime.datetime.utcnow()
    
    if chaos.scenario == "latency" or chaos.scenario == "all":
        screen = chaos.screen or "Reports"
        for i in range(5):
            events_to_add.append(TelemetryEvent(
                id="tel_lat_" + str(uuid.uuid4())[:8],
                project_id=1,
                type="performance",
                screen=screen,
                details={"latency": random.randint(1100, 1300)},
                timestamp=now - datetime.timedelta(minutes=i)
            ))
            
    if chaos.scenario == "rage_click" or chaos.scenario == "all":
        screen = chaos.screen or "ClientAppContainer"
        for i in range(5):
            events_to_add.append(TelemetryEvent(
                id="tel_rage_" + str(uuid.uuid4())[:8],
                project_id=1,
                type="click",
                screen=screen,
                details={"rage": "true"},
                timestamp=now - datetime.timedelta(seconds=i)
            ))
            
    if chaos.scenario == "cta_low" or chaos.scenario == "all":
        screen = chaos.screen or "SubscribeCard"
        for i in range(50):
            events_to_add.append(TelemetryEvent(
                id="tel_ctav_" + str(uuid.uuid4())[:8],
                project_id=1,
                type="cta_view",
                screen=screen,
                details={},
                timestamp=now - datetime.timedelta(minutes=i)
            ))
        events_to_add.append(TelemetryEvent(
            id="tel_ctac_" + str(uuid.uuid4())[:8],
            project_id=1,
            type="cta_click",
            screen=screen,
            details={},
            timestamp=now
        ))

    if chaos.scenario == "error" or chaos.scenario == "all":
        screen = chaos.screen or "Global"
        for i in range(3):
            events_to_add.append(TelemetryEvent(
                id="tel_err_" + str(uuid.uuid4())[:8],
                project_id=1,
                type="error",
                screen=screen,
                details={"message": "TypeError: Cannot read properties of undefined (reading 'map')", "stack": "at render (page.tsx:120)"},
                timestamp=now - datetime.timedelta(minutes=i*2)
            ))
            
    if not events_to_add:
        raise HTTPException(status_code=400, detail="Invalid chaos scenario")
        
    for ev in events_to_add:
        db.add(ev)
    db.commit()
    
    return {"message": f"Successfully injected {len(events_to_add)} chaos telemetry events for scenario '{chaos.scenario}'"}

@router.get("/stats")
def get_telemetry_stats(project_id: int = 1, db: Session = Depends(get_db)):
    events = db.query(TelemetryEvent).filter(TelemetryEvent.project_id == project_id).all()
    
    screen_views = {}
    latencies = {}
    cta_views = 0
    cta_clicks = 0
    error_count = 0

    for e in events:
        if e.type == "page_view":
            screen_views[e.screen] = screen_views.get(e.screen, 0) + 1
        elif e.type == "performance" and "latency" in e.details:
            if e.screen not in latencies:
                latencies[e.screen] = []
            latencies[e.screen].append(e.details["latency"])
        elif e.type == "cta_view":
            cta_views += 1
        elif e.type == "cta_click":
            cta_clicks += 1
        elif e.type == "error":
            error_count += 1

    # Calculate average latency per screen
    avg_latency = {}
    for screen, list_lats in latencies.items():
        if list_lats:
            avg_latency[screen] = round(sum(list_lats) / len(list_lats))

    # Calculate CTR
    ctr = 0.0
    if cta_views > 0:
        ctr = round((cta_clicks / cta_views) * 100, 2)

    return {
        "screenViews": screen_views,
        "avgLatency": avg_latency,
        "ctaStats": {
            "views": cta_views,
            "clicks": cta_clicks,
            "ctr": ctr
        },
        "errorCount": error_count
    }

@router.get("/insights")
def get_insights():
    from backend.app.services.analytics import analytics_service
    return analytics_service.get_behavioral_insights()
