"""
Shared data models for the Risk Score Calculation System
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# SQLAlchemy setup
Base = declarative_base()

# Database models
class Risk(Base):
    __tablename__ = "risks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    category = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class RiskScore(Base):
    __tablename__ = "risk_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, unique=True, nullable=False)
    total_value = Column(Float, nullable=False, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow)

# Pydantic models for API
class RiskCreate(BaseModel):
    name: str
    value: float
    category: str

class RiskUpdate(BaseModel):
    name: Optional[str] = None
    value: Optional[float] = None
    category: Optional[str] = None  # Present for validation but updates are not allowed

class RiskResponse(BaseModel):
    id: int
    name: str
    value: float
    category: str
    created_at: datetime
    updated_at: datetime

class RiskScoreResponse(BaseModel):
    id: int
    category: str
    total_value: float
    last_updated: datetime

class EventData(BaseModel):
    event_type: str  # "RiskCreated", "RiskUpdated", "RiskDeleted"
    risk_id: int
    category: str
    value: float
    name: str
    previous_value: float = 0.0  # For updates and deletes
    timestamp: str = datetime.utcnow().isoformat()

# Database setup
def get_database_url():
    return "sqlite:///./data/risks.db"

def get_score_database_url():
    return "sqlite:///./data/scores.db"

def create_risk_engine():
    engine = create_engine(get_database_url(), connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return engine

def create_score_engine():
    engine = create_engine(get_score_database_url(), connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return engine

def get_risk_session():
    engine = create_risk_engine()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()

def get_score_session():
    engine = create_score_engine()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()
