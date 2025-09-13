# Event-Driven Risk Score Calculation System

A simple MVP implementation of an event-driven risk score calculation system that automatically recalculates risk scores when risk data changes.

## Architecture

- **Risk Management Service** (Port 8000): Handles CRUD operations for Risk entities
- **Risk Score Calculation Service** (Port 8001): Consumes events and calculates risk scores by category
- **Event Communication**: HTTP-based event publishing between services

## Features

- ✅ Create, read, update, delete risks
- ✅ Automatic risk score calculation by category
- ✅ Real-time event-driven updates
- ✅ Simple HTTP API
- ✅ SQLite database storage

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start Services

**Terminal 1 - Risk Score Calculation Service:**
```bash
python score_service.py
```

**Terminal 2 - Risk Management Service:**
```bash
python risk_service.py
```

### 3. Test the System
```bash
python test_demo.py
```

## API Endpoints

### Risk Management Service (Port 8000)

- `GET /` - Service status
- `GET /health` - Health check
- `POST /risks` - Create risk
- `GET /risks` - List all risks
- `GET /risks/{id}` - Get risk by ID
- `PUT /risks/{id}` - Update risk
- `DELETE /risks/{id}` - Delete risk

### Risk Score Calculation Service (Port 8001)

- `GET /` - Service status
- `GET /health` - Health check
- `POST /events` - Receive risk events
- `GET /scores` - List all risk scores
- `GET /scores/{category}` - Get score by category
- `POST /recalculate` - Manually trigger recalculation

## Example Usage

### Create a Risk
```bash
curl -X POST "http://localhost:8000/risks" \
  -H "Content-Type: application/json" \
  -d '{"name": "Credit Risk", "value": 100, "category": "financial"}'
```

### Check Risk Scores
```bash
curl "http://localhost:8001/scores"
```

### Update a Risk
```bash
curl -X PUT "http://localhost:8000/risks/1" \
  -H "Content-Type: application/json" \
  -d '{"name": "Credit Risk", "value": 150, "category": "financial"}'
```

## Data Models

### Risk
- `id`: Integer (Primary Key)
- `name`: String
- `value`: Float
- `category`: String
- `created_at`: DateTime
- `updated_at`: DateTime

### RiskScore
- `id`: Integer (Primary Key)
- `category`: String (Unique)
- `total_value`: Float
- `last_updated`: DateTime

## Event Types

- `RiskCreated`: When a new risk is created
- `RiskUpdated`: When an existing risk is updated
- `RiskDeleted`: When a risk is deleted

## Project Structure

```
risk-calculator/
├── risk_service.py          # Risk Management Service
├── score_service.py         # Risk Score Calculation Service
├── models.py               # Shared data models
├── requirements.txt        # Dependencies
├── test_demo.py           # Demo script
└── README.md              # This file
```

## Development

This is an MVP implementation focused on core functionality. Future enhancements could include:

- Authentication and authorization
- Advanced error handling and retry mechanisms
- Message queue integration (Redis/RabbitMQ)
- Database migration to PostgreSQL
- Monitoring and logging
- Docker containerization
- Comprehensive testing suite

## License

This project is for demonstration purposes.
