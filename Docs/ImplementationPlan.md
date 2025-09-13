# Implementation Plan: Event-Driven Risk Score Calculation System (1-Day MVP)

## Overview

This document provides a simplified implementation plan for building a working MVP of the event-driven risk score calculation system within a single day. The plan focuses on core functionality only, with minimal setup and maximum efficiency.

## Project Timeline

**Total Duration**: 1 day (8 hours)  
**Team Size**: 1 developer  
**Start Date**: September 13, 2025

## Hour 1-2: Project Setup & Risk Management Service

### 1.1 Quick Project Setup (30 minutes)
- [ ] Create project directory structure
- [ ] Initialize Git repository
- [ ] Create single requirements.txt with all dependencies
- [ ] Set up basic project structure

### 1.2 Risk Management Service (90 minutes)
- [ ] Create FastAPI app with SQLite
- [ ] Define Risk model (id, name, value, category)
- [ ] Implement basic CRUD endpoints:
  - [ ] POST /risks (create)
  - [ ] GET /risks (list)
  - [ ] PUT /risks/{id} (update)
  - [ ] DELETE /risks/{id} (delete)
- [ ] Add simple event publishing (HTTP POST)
- [ ] Test basic functionality

**Deliverable**: Working Risk Management Service

## Hour 3-4: Risk Score Calculation Service

### 2.1 Risk Score Service (90 minutes)
- [ ] Create FastAPI app with SQLite
- [ ] Define RiskScore model (category, total_value)
- [ ] Implement event consumption endpoint (POST /events)
- [ ] Implement score calculation logic
- [ ] Add score query endpoints:
  - [ ] GET /scores (list all)
  - [ ] GET /scores/{category} (get by category)
- [ ] Test basic functionality

### 2.2 Integration (30 minutes)
- [ ] Connect both services via HTTP
- [ ] Test end-to-end flow
- [ ] Fix any integration issues

**Deliverable**: Working Risk Score Calculation Service

## Hour 5-6: Event System & Integration

### 3.1 Event System (60 minutes)
- [ ] Implement HTTP event publishing in Risk Service
- [ ] Implement event consumption in Score Service
- [ ] Add basic error handling
- [ ] Test event flow

### 3.2 Basic Testing (60 minutes)
- [ ] Create simple test data
- [ ] Test CRUD operations
- [ ] Test event publishing and consumption
- [ ] Test score calculation accuracy
- [ ] Manual testing with curl/Postman

**Deliverable**: Fully integrated system

## Hour 7-8: Polish & Documentation

### 4.1 Basic Error Handling (30 minutes)
- [ ] Add basic error responses
- [ ] Add input validation
- [ ] Handle service communication failures

### 4.2 Documentation & Testing (90 minutes)
- [ ] Create simple README
- [ ] Add basic API documentation
- [ ] Create test script
- [ ] Final integration testing
- [ ] Prepare demo data

**Deliverable**: Complete MVP ready for demonstration

## Simplified Technical Specifications

### MVP Technology Stack
- **Python**: 3.8+
- **Framework**: FastAPI
- **Database**: SQLite (in-memory for simplicity)
- **HTTP Client**: httpx
- **ORM**: SQLAlchemy
- **Validation**: Pydantic

### Simplified Project Structure
```
risk-calculator/
├── risk_service.py          # Risk Management Service
├── score_service.py         # Risk Score Calculation Service
├── models.py               # Shared data models
├── requirements.txt        # Dependencies
├── test_demo.py           # Demo script
└── README.md              # Basic documentation
```

### Dependencies (requirements.txt)
```
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
httpx==0.25.2
pydantic==2.5.0
```

## MVP Success Criteria

### Core Functionality (Must Have)
- [ ] Create, read, update, delete risks
- [ ] Events are published when risks change
- [ ] Risk scores are calculated by category
- [ ] Scores update automatically when risks change
- [ ] Both services can run simultaneously

### Basic Quality (Should Have)
- [ ] Basic input validation
- [ ] Error handling for common failures
- [ ] Simple API responses
- [ ] Working demo script

### Nice to Have (If Time Permits)
- [ ] Basic logging
- [ ] Health check endpoints
- [ ] Simple documentation

## Quick Start Guide

### Running the MVP
1. **Install dependencies**: `pip install -r requirements.txt`
2. **Start Risk Score Service**: `python score_service.py` (Port 8001)
3. **Start Risk Management Service**: `python risk_service.py` (Port 8000)
4. **Run demo**: `python test_demo.py`

### Testing the System
```bash
# Create a risk
curl -X POST "http://localhost:8000/risks" \
  -H "Content-Type: application/json" \
  -d '{"name": "Credit Risk", "value": 100, "category": "financial"}'

# Check risk scores
curl "http://localhost:8001/scores"

# Update a risk
curl -X PUT "http://localhost:8000/risks/1" \
  -H "Content-Type: application/json" \
  -d '{"name": "Credit Risk", "value": 150, "category": "financial"}'

# Check updated scores
curl "http://localhost:8001/scores"
```

## What's Excluded from MVP

### Not Included (Future Enhancements)
- Authentication/Authorization
- Advanced error handling
- Monitoring and logging
- Database persistence
- Docker containerization
- Comprehensive testing
- Production security
- Performance optimization
- Documentation

### Focus Areas
- **Core functionality only**
- **Working end-to-end flow**
- **Basic error handling**
- **Simple demonstration**

## Conclusion

This simplified 1-day MVP plan focuses on delivering the core functionality of the event-driven risk score calculation system. The plan prioritizes working software over comprehensive features, ensuring a demonstrable solution within 8 hours.

**Key Success Factors:**
- Focus on core functionality only
- Use simple, proven technologies
- Minimize setup complexity
- Prioritize working end-to-end flow
- Prepare for future enhancements

---

**Document Version**: 2.0 (Simplified MVP)  
**Date**: September 13, 2025  
**Status**: Ready for 1-Day Implementation
