"""
Risk Management Service
Handles CRUD operations for Risk entities and publishes events via queue
"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import asyncio
from datetime import datetime
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from models import (
    Risk, RiskCreate, RiskUpdate, RiskResponse, EventData,
    get_risk_session, get_database_url
)
from utils.dynamic_event_queue import enqueue_event, get_queue_status
from utils.health_checker import initialize_health_checker, check_score_service_health, is_score_service_available

app = FastAPI(title="Risk Management Service", version="1.0.0")

# Dependency to get database session
def get_db():
    db = get_risk_session()
    try:
        yield db
    finally:
        db.close()

# Dependency to check score service health
def check_score_service():
    """Ensure score service is available before processing requests"""
    if not is_score_service_available():
        raise HTTPException(
            status_code=503,
            detail="Score service is not available. Risk operations cannot be processed."
        )
    
    # Verify health on each request
    if not check_score_service_health():
        raise HTTPException(
            status_code=503,
            detail="Score service health check failed. Risk operations cannot be processed."
        )

def publish_event(event_data: EventData):
    """Publish event to event queue"""
    try:
        event_dict = {
            "event_type": event_data.event_type,
            "risk_id": event_data.risk_id,
            "category": event_data.category,
            "value": event_data.value,
            "name": event_data.name,
            "previous_value": event_data.previous_value,
            "timestamp": event_data.timestamp
        }
        event_id = enqueue_event(event_dict)
        print(f"📤 Event {event_id} queued: {event_data.event_type} for {event_data.category}")
        return event_id
    except Exception as e:
        print(f"❌ Error queuing event: {e}")
        return None

@app.get("/")
async def root():
    return {"message": "Risk Management Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "risk-management"}

@app.get("/queue/status")
async def get_queue_status_endpoint():
    """Get event queue status"""
    return get_queue_status()

@app.post("/risks", response_model=RiskResponse)
async def create_risk(risk: RiskCreate, db: Session = Depends(get_db), _: None = Depends(check_score_service)):
    """Create a new risk"""
    try:
        # Create risk in database
        db_risk = Risk(
            name=risk.name,
            value=risk.value,
            category=risk.category
        )
        db.add(db_risk)
        db.commit()
        db.refresh(db_risk)
        
        # Publish event
        event_data = EventData(
            event_type="RiskCreated",
            risk_id=db_risk.id,
            category=db_risk.category,
            value=db_risk.value,
            name=db_risk.name,
            previous_value=0.0  # New risk, no previous value
        )
        publish_event(event_data)
        
        return db_risk
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risks", response_model=List[RiskResponse])
async def list_risks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all risks"""
    risks = db.query(Risk).offset(skip).limit(limit).all()
    return risks

@app.get("/risks/{risk_id}", response_model=RiskResponse)
async def get_risk(risk_id: int, db: Session = Depends(get_db)):
    """Get a specific risk by ID"""
    risk = db.query(Risk).filter(Risk.id == risk_id).first()
    if not risk:
        raise HTTPException(status_code=404, detail="Risk not found")
    return risk

@app.put("/risks/{risk_id}", response_model=RiskResponse)
async def update_risk(risk_id: int, risk_update: RiskUpdate, db: Session = Depends(get_db), _: None = Depends(check_score_service)):
    """Update a risk"""
    db_risk = db.query(Risk).filter(Risk.id == risk_id).first()
    if not db_risk:
        raise HTTPException(status_code=404, detail="Risk not found")
    
    try:
        # Validate that category is not being updated
        if risk_update.category is not None and risk_update.category != db_risk.category:
            raise HTTPException(
                status_code=400, 
                detail="Category updates are not allowed. To change category, delete the risk and create a new one."
            )
        
        # Store old value for event (category cannot be changed)
        old_value = db_risk.value
        
        # Update fields (only name and value can be updated)
        if risk_update.name is not None:
            db_risk.name = risk_update.name
        if risk_update.value is not None:
            db_risk.value = risk_update.value
        
        # Note: Category updates are not allowed to maintain event-driven logic integrity
        
        db.commit()
        db.refresh(db_risk)
        
        # Publish event with previous value for optimization
        event_data = EventData(
            event_type="RiskUpdated",
            risk_id=db_risk.id,
            category=db_risk.category,
            value=db_risk.value,
            name=db_risk.name,
            previous_value=old_value  # Previous value for efficient calculation
        )
        publish_event(event_data)
        
        return db_risk
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/risks/{risk_id}")
async def delete_risk(risk_id: int, db: Session = Depends(get_db), _: None = Depends(check_score_service)):
    """Delete a risk"""
    db_risk = db.query(Risk).filter(Risk.id == risk_id).first()
    if not db_risk:
        raise HTTPException(status_code=404, detail="Risk not found")
    
    try:
        # Store values for event
        category = db_risk.category
        value = db_risk.value
        name = db_risk.name
        
        # Delete from database
        db.delete(db_risk)
        db.commit()
        
        # Publish event
        event_data = EventData(
            event_type="RiskDeleted",
            risk_id=risk_id,
            category=category,
            value=0.0,  # Deleted risk has no value
            name=name,
            previous_value=value  # Previous value to subtract from total
        )
        publish_event(event_data)
        
        return {"message": "Risk deleted successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    import sys
    
    print("Starting Risk Management Service...")
    print("Checking score service dependency...")
    
    # Initialize health checker and wait for score service
    if not initialize_health_checker():
        print("ERROR: Failed to start: Score service is not available")
        print("   Please start the score service first:")
        print("   python score_service.py")
        sys.exit(1)
    
    print("SUCCESS: Score service is available")
    print("Starting Risk Management Service on http://localhost:8000")
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=8000)
    except KeyboardInterrupt:
        print("\nRisk Management Service stopped")
    except Exception as e:
        print(f"ERROR: Risk Management Service failed: {e}")
        sys.exit(1)
