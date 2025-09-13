# Event-Driven Risk Score Calculation System - Architecture Diagram

## System Overview

This document contains the architecture diagram for the event-driven risk score calculation system as defined in the feasibility study.

## Architecture Diagram

```mermaid
graph TB
    User["👤 End User"]
    
    subgraph "Risk Management Service (Port 8000)"
        RiskAPI["🔗 Risk API<br/>FastAPI"]
        RiskService["⚙️ Risk Service<br/>Business Logic"]
        RiskDB[("🗄️ Risk Database<br/>SQLite")]
        EventPublisher["📤 Event Publisher<br/>HTTP Client"]
    end
    
    subgraph "Risk Score Calculation Service (Port 8001)"
        ScoreAPI["🔗 Score API<br/>FastAPI"]
        EventConsumer["📥 Event Consumer<br/>HTTP Endpoint"]
        ScoreService["⚙️ Score Service<br/>Calculation Logic"]
        ScoreDB[("🗄️ Score Database<br/>SQLite")]
    end
    
    subgraph "External Systems"
        Monitoring["📊 Monitoring<br/>& Logging"]
    end
    
    User -->|"1. Create/Update Risk"| RiskAPI
    RiskAPI -->|"2. Process Request"| RiskService
    RiskService -->|"3. Persist Risk"| RiskDB
    RiskService -->|"4. Publish Event"| EventPublisher
    EventPublisher -->|"5. HTTP POST Event"| EventConsumer
    EventConsumer -->|"6. Process Event"| ScoreService
    ScoreService -->|"7. Calculate Score"| ScoreDB
    ScoreService -->|"8. Query Risks by Category"| RiskDB
    ScoreAPI -->|"9. Get Risk Scores"| User
    
    RiskAPI -->|"Health Checks"| Monitoring
    ScoreAPI -->|"Health Checks"| Monitoring
    EventPublisher -->|"Event Metrics"| Monitoring
    EventConsumer -->|"Processing Metrics"| Monitoring
    
    classDef serviceBox fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef database fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef user fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    classDef external fill:#fff3e0,stroke:#e65100,stroke-width:2px
    
    class RiskAPI,RiskService,EventPublisher,ScoreAPI,EventConsumer,ScoreService serviceBox
    class RiskDB,ScoreDB database
    class User user
    class Monitoring external
```

## Component Details

### Risk Management Service (Port 8000)
- **Risk API**: FastAPI REST endpoints for CRUD operations
- **Risk Service**: Business logic for risk management
- **Risk Database**: SQLite database storing Risk entities
- **Event Publisher**: HTTP client for publishing events

### Risk Score Calculation Service (Port 8001)
- **Score API**: FastAPI REST endpoints for score queries
- **Event Consumer**: HTTP endpoint for receiving events
- **Score Service**: Business logic for score calculations
- **Score Database**: SQLite database storing RiskScore entities

### Data Flow Sequence
1. **User** creates/updates a risk via Risk API
2. **Risk Service** processes the request and persists to Risk Database
3. **Event Publisher** sends HTTP POST event to Score Service
4. **Event Consumer** receives the event
5. **Score Service** queries risks by category from Risk Database
6. **Score Service** calculates new score and persists to Score Database
7. **User** can query risk scores via Score API

## Event Schema

```json
{
  "event_type": "RiskCreated|RiskUpdated|RiskDeleted",
  "risk_id": "risk_123",
  "category": "financial",
  "value": 150.50,
  "name": "Credit Risk",
  "timestamp": "2025-09-13T08:42:00Z"
}
```

## Technology Stack

| Component | Technology |
|-----------|------------|
| Web Framework | FastAPI (Python) |
| Database | SQLite |
| Event Transport | HTTP POST |
| HTTP Client | httpx |
| ORM | SQLAlchemy |
| Validation | Pydantic |

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        DevRisk[Risk Service<br/>localhost:8000]
        DevScore[Score Service<br/>localhost:8001]
        DevRiskDB[risks.db]
        DevScoreDB[scores.db]
    end
    
    subgraph "Production Environment"
        ProdRisk[Risk Service<br/>Container]
        ProdScore[Score Service<br/>Container]
        ProdRiskDB[PostgreSQL<br/>Risk Data]
        ProdScoreDB[PostgreSQL<br/>Score Data]
        LoadBalancer[Load Balancer]
    end
    
    DevRisk --> DevRiskDB
    DevScore --> DevScoreDB
    ProdRisk --> ProdRiskDB
    ProdScore --> ProdScoreDB
    LoadBalancer --> ProdRisk
    LoadBalancer --> ProdScore
```

## Scalability Path

### Phase 1: MVP (Current)
- Direct HTTP communication
- SQLite databases
- Single instance services

### Phase 2: Enhanced Reliability
- Message queue (Redis/RabbitMQ)
- Event persistence
- Retry mechanisms

### Phase 3: Production Scale
- PostgreSQL databases
- Horizontal scaling
- Load balancers
- Container orchestration

## Security Considerations

- **API Authentication**: JWT tokens or API keys
- **Event Validation**: Schema validation for incoming events
- **Database Security**: Encrypted connections in production
- **Network Security**: HTTPS for all communications

## Monitoring & Observability

- **Health Checks**: `/health` endpoints for both services
- **Metrics**: Event processing rates, calculation latency
- **Logging**: Structured logging with correlation IDs
- **Alerting**: Failed event processing, calculation errors
- **Tracing**: Request tracing across services

---

**Document Version**: 1.0  
**Date**: September 13, 2025  
**Status**: Architecture Design Complete
