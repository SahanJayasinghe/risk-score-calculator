"""
Risk Management Service
Handles CRUD operations for Risk entities and publishes events
"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import httpx
import asyncio
from models import (
    Risk, RiskCreate, RiskUpdate, RiskResponse, EventData,
    get_risk_session, get_database_url
)

app = FastAPI(title="Risk Management Service", version="1.0.0")

# Dependency to get database session
def get_db():
    db = get_risk_session()
    try:
        yield db
    finally:
        db.close()

# Event publishing configuration
SCORE_SERVICE_URL = "http://localhost:8001"

async def publish_event(event_data: EventData):
    """Publish event to Risk Score Calculation Service"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{SCORE_SERVICE_URL}/events",
                json=event_data.model_dump(),
                timeout=5.0
            )
            if response.status_code != 200:
                print(f"Failed to publish event: {response.status_code}")
    except Exception as e:
        print(f"Error publishing event: {e}")

@app.get("/")
async def root():
    return {"message": "Risk Management Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "risk-management"}

@app.post("/risks", response_model=RiskResponse)
async def create_risk(risk: RiskCreate, db: Session = Depends(get_db)):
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
            name=db_risk.name
        )
        await publish_event(event_data)
        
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
async def update_risk(risk_id: int, risk_update: RiskUpdate, db: Session = Depends(get_db)):
    """Update a risk"""
    db_risk = db.query(Risk).filter(Risk.id == risk_id).first()
    if not db_risk:
        raise HTTPException(status_code=404, detail="Risk not found")
    
    try:
        # Store old values for event
        old_category = db_risk.category
        old_value = db_risk.value
        
        # Update fields
        if risk_update.name is not None:
            db_risk.name = risk_update.name
        if risk_update.value is not None:
            db_risk.value = risk_update.value
        if risk_update.category is not None:
            db_risk.category = risk_update.category
        
        db.commit()
        db.refresh(db_risk)
        
        # Publish event
        event_data = EventData(
            event_type="RiskUpdated",
            risk_id=db_risk.id,
            category=db_risk.category,
            value=db_risk.value,
            name=db_risk.name
        )
        await publish_event(event_data)
        
        return db_risk
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/risks/{risk_id}")
async def delete_risk(risk_id: int, db: Session = Depends(get_db)):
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
            value=value,
            name=name
        )
        await publish_event(event_data)
        
        return {"message": "Risk deleted successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("Starting Risk Management Service on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
