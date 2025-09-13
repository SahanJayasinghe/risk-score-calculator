"""
Risk Score Calculation Service
Consumes events from Risk Management Service and calculates risk scores by category
"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import httpx
from models import (
    Risk, RiskScore, RiskScoreResponse, EventData,
    get_score_session, get_risk_session
)

app = FastAPI(title="Risk Score Calculation Service", version="1.0.0")

# Dependency to get database session
def get_db():
    db = get_score_session()
    try:
        yield db
    finally:
        db.close()

def get_risk_db():
    """Get risk database session for querying risks"""
    db = get_risk_session()
    try:
        yield db
    finally:
        db.close()

async def recalculate_category_score(category: str):
    """Recalculate risk score for a specific category"""
    try:
        # Get risk database session
        risk_db = next(get_risk_db())
        
        # Query all risks for this category
        risks = risk_db.query(Risk).filter(Risk.category == category).all()
        
        # Calculate total value
        total_value = sum(risk.value for risk in risks)
        
        # Get or create risk score record
        score_db = next(get_db())
        risk_score = score_db.query(RiskScore).filter(RiskScore.category == category).first()
        
        if risk_score:
            risk_score.total_value = total_value
        else:
            risk_score = RiskScore(category=category, total_value=total_value)
            score_db.add(risk_score)
        
        score_db.commit()
        print(f"Updated risk score for category '{category}': {total_value}")
        
    except Exception as e:
        print(f"Error recalculating score for category {category}: {e}")
    finally:
        risk_db.close()
        score_db.close()

@app.get("/")
async def root():
    return {"message": "Risk Score Calculation Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "risk-score-calculation"}

@app.post("/events")
async def handle_risk_event(event: EventData, db: Session = Depends(get_db)):
    """Handle risk events from Risk Management Service"""
    try:
        print(f"Received event: {event.event_type} for risk {event.risk_id} in category {event.category}")
        
        # Recalculate score for the affected category
        await recalculate_category_score(event.category)
        
        # If category changed, also recalculate old category
        if event.event_type == "RiskUpdated":
            # Note: In a real implementation, we'd need to track the old category
            # For simplicity, we'll recalculate all categories
            await recalculate_all_scores()
        
        return {"message": "Event processed successfully"}
    except Exception as e:
        print(f"Error processing event: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def recalculate_all_scores():
    """Recalculate all risk scores"""
    try:
        # Get all unique categories from risks
        risk_db = next(get_risk_db())
        categories = risk_db.query(Risk.category).distinct().all()
        
        for (category,) in categories:
            await recalculate_category_score(category)
            
    except Exception as e:
        print(f"Error recalculating all scores: {e}")
    finally:
        risk_db.close()

@app.get("/scores", response_model=List[RiskScoreResponse])
async def list_scores(db: Session = Depends(get_db)):
    """List all risk scores"""
    scores = db.query(RiskScore).all()
    return scores

@app.get("/scores/{category}", response_model=RiskScoreResponse)
async def get_score_by_category(category: str, db: Session = Depends(get_db)):
    """Get risk score for a specific category"""
    score = db.query(RiskScore).filter(RiskScore.category == category).first()
    if not score:
        # If no score exists, calculate it
        await recalculate_category_score(category)
        score = db.query(RiskScore).filter(RiskScore.category == category).first()
        if not score:
            raise HTTPException(status_code=404, detail="Category not found")
    return score

@app.post("/recalculate")
async def trigger_recalculation(db: Session = Depends(get_db)):
    """Manually trigger recalculation of all scores"""
    try:
        await recalculate_all_scores()
        return {"message": "Recalculation completed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("Starting Risk Score Calculation Service on http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
