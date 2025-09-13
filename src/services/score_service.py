"""
Risk Score Calculation Service
Consumes events from event queue and calculates risk scores by category
"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from models import (
    Risk, RiskScore, RiskScoreResponse, EventData,
    get_score_session, get_risk_session
)
from utils.dynamic_event_queue import initialize_dynamic_event_processor, stop_dynamic_event_processor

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

def recalculate_category_score(category: str):
    """Recalculate risk score for a specific category (legacy method - inefficient)"""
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
        print(f"📊 Updated risk score for category '{category}': {total_value}")
        
    except Exception as e:
        print(f"❌ Error recalculating score for category {category}: {e}")
        raise e
    finally:
        risk_db.close()
        score_db.close()

def update_category_score_optimized(category: str, new_value: float, previous_value: float, event_type: str):
    """Optimized risk score update using delta calculation"""
    try:
        score_db = next(get_db())
        risk_score = score_db.query(RiskScore).filter(RiskScore.category == category).first()
        
        if event_type == "RiskCreated":
            # Add new value to existing score
            if risk_score:
                risk_score.total_value += new_value
            else:
                risk_score = RiskScore(category=category, total_value=new_value)
                score_db.add(risk_score)
                
        elif event_type == "RiskUpdated":
            # Update: subtract previous, add new
            if risk_score:
                risk_score.total_value = risk_score.total_value - previous_value + new_value
            else:
                # If no existing score, create with new value
                risk_score = RiskScore(category=category, total_value=new_value)
                score_db.add(risk_score)
                
        elif event_type == "RiskDeleted":
            # Delete: subtract previous value
            if risk_score:
                risk_score.total_value -= previous_value
                # Ensure score doesn't go negative
                if risk_score.total_value < 0:
                    risk_score.total_value = 0
            # If no existing score, deletion has no effect
        
        score_db.commit()
        print(f"⚡ Optimized update for '{category}': {event_type} (prev: {previous_value}, new: {new_value}) = {risk_score.total_value}")
        
    except Exception as e:
        print(f"❌ Error in optimized score update: {e}")
        raise e
    finally:
        score_db.close()

def process_event(event):
    """Process a single event from the queue using optimized calculation"""
    try:
        print(f"🔄 Processing event: {event.event_type} for risk {event.risk_id} in category {event.category}")
        
        # Use optimized calculation instead of full recalculation
        update_category_score_optimized(
            category=event.category,
            new_value=event.value,
            previous_value=event.previous_value,
            event_type=event.event_type
        )
        
        print(f"✅ Event {event.id} processed successfully for category '{event.category}'")
    except Exception as e:
        print(f"❌ Error processing event {event.id} in category '{event.category}': {e}")
        raise e

@app.get("/")
async def root():
    return {"message": "Risk Score Calculation Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "risk-score-calculation"}

# Remove the old HTTP event endpoint since we're using the queue now

def recalculate_all_scores():
    """Recalculate all risk scores"""
    try:
        # Get all unique categories from risks
        risk_db = next(get_risk_db())
        categories = risk_db.query(Risk.category).distinct().all()
        
        for (category,) in categories:
            recalculate_category_score(category)
            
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
        recalculate_all_scores()
        return {"message": "Recalculation completed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("Starting Risk Score Calculation Service on http://localhost:8001")
    
    # Initialize dynamic event processor with parallel processing
    initialize_dynamic_event_processor(process_event, max_workers=10)
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=8001)
    finally:
        # Clean up dynamic event processor on shutdown
        stop_dynamic_event_processor()
