import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from backend.app.core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    root_path = Column(String, nullable=False)
    description = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    telemetry_events = relationship("TelemetryEvent", back_populates="project", cascade="all, delete-orphan")
    suggestions = relationship("AISuggestion", back_populates="project", cascade="all, delete-orphan")
    deployments = relationship("DeploymentRecord", back_populates="project", cascade="all, delete-orphan")
    performance_reports = relationship("PerformanceReport", back_populates="project", cascade="all, delete-orphan")
    security_scans = relationship("SecurityScan", back_populates="project", cascade="all, delete-orphan")

class TelemetryEvent(Base):
    __tablename__ = "telemetry_events"
    
    id = Column(String, primary_key=True, index=True) # UUID generated
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    type = Column(String, nullable=False, index=True)  # click, hover, page_view, performance, error
    screen = Column(String, nullable=False, index=True) # Dashboard, Reports, LegacyPortal, etc.
    details = Column(JSON, nullable=False)            # Custom variables: latency, coords, exception details
    
    # Relationships
    project = relationship("Project", back_populates="telemetry_events")

class AISuggestion(Base):
    __tablename__ = "ai_suggestions"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String, nullable=False, index=True)  # performance, cleanup, ui, security, accessibility
    risk = Column(String, nullable=False)                  # low, medium, high
    confidence = Column(Float, nullable=False)             # percentage value
    explanation = Column(JSON, nullable=False)             # why, expected impact, rollback instructions
    diff_content = Column(JSON, nullable=False)            # files: [{filename, beforeCode, afterCode}]
    status = Column(String, default="pending", index=True) # pending, sandbox_running, sandbox_passed, sandbox_failed, deployed, rolled_back
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="suggestions")
    deployments = relationship("DeploymentRecord", back_populates="suggestion")

class DeploymentRecord(Base):
    __tablename__ = "deployments"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    suggestion_id = Column(Integer, ForeignKey("ai_suggestions.id"), nullable=True)
    version_tag = Column(String, nullable=False, index=True) # e.g. v1.1.0
    snapshot_path = Column(String, nullable=False)           # directory/zip path to file backups
    status = Column(String, nullable=False)                  # success, failed, rolled_back
    logs = Column(Text, nullable=True)
    deployed_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="deployments")
    suggestion = relationship("AISuggestion", back_populates="deployments")

class PerformanceReport(Base):
    __tablename__ = "performance_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    score = Column(Float, nullable=False)
    metrics = Column(JSON, nullable=False) # LCP, CLS, INP, CPU, memory
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="performance_reports")

class SecurityScan(Base):
    __tablename__ = "security_scans"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    findings = Column(JSON, nullable=False) # raw scanner findings list
    vulnerability_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="security_scans")

class AgentLog(Base):
    __tablename__ = "agent_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String, nullable=False, index=True)
    input_query = Column(Text, nullable=True)
    action_taken = Column(Text, nullable=True)
    output_response = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
