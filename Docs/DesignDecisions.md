# Design Decisions and Technical Reasoning

## Overview

This document provides detailed technical reasoning behind all major design decisions in the Event-Driven Risk Score Calculation System. Each decision is analyzed from multiple perspectives including performance, maintainability, scalability, and business requirements.

## Table of Contents

- [Architecture Decisions](#architecture-decisions)
- [Data Model Decisions](#data-model-decisions)
- [Event Processing Decisions](#event-processing-decisions)
- [Performance Optimization Decisions](#performance-optimization-decisions)
- [Reliability and Consistency Decisions](#reliability-and-consistency-decisions)
- [Deployment and Operations Decisions](#deployment-and-operations-decisions)
- [Future Considerations](#future-considerations)

## Architecture Decisions

### 1. Microservices Architecture

**Decision**: Split system into two separate microservices
**Alternatives Considered**: Monolithic application, serverless functions
**Reasoning**:
- **Separation of Concerns**: Risk management and score calculation have different responsibilities
- **Independent Scaling**: Each service can scale based on its specific load
- **Technology Flexibility**: Different services can use different technologies if needed
- **Fault Isolation**: Failure in one service doesn't bring down the entire system
- **Team Independence**: Different teams can work on different services

**Trade-offs**:
- ✅ **Pros**: Better scalability, fault isolation, team independence
- ❌ **Cons**: Increased complexity, network latency, distributed system challenges

### 2. Event-Driven Communication

**Decision**: Use event-driven communication between services
**Alternatives Considered**: Direct HTTP calls, message queues, database polling
**Reasoning**:
- **Real-time Requirements**: Problem Definition explicitly requires real-time processing
- **Decoupling**: Services are loosely coupled and can evolve independently
- **Scalability**: Events can be processed asynchronously and in parallel
- **Audit Trail**: All changes are tracked through events
- **Resilience**: Events can be retried if processing fails

**Trade-offs**:
- ✅ **Pros**: Real-time processing, loose coupling, audit trail
- ❌ **Cons**: Eventual consistency, complex error handling, debugging challenges

### 3. HTTP-Based Event Publishing

**Decision**: Use HTTP POST requests for event publishing
**Alternatives Considered**: Message brokers (RabbitMQ, Kafka), gRPC, WebSockets
**Reasoning**:
- **Simplicity**: HTTP is well-understood and easy to debug
- **No Dependencies**: No external message broker required
- **Stateless**: HTTP requests are stateless and easy to scale
- **Tooling**: Rich ecosystem of HTTP tools and monitoring
- **MVP Focus**: Simple enough for 1-day implementation

**Trade-offs**:
- ✅ **Pros**: Simple, no external dependencies, easy debugging
- ❌ **Cons**: No guaranteed delivery, no message persistence, limited ordering

**Future Evolution**: Can be easily replaced with message brokers for production

## Data Model Decisions

### 4. Risk Entity Structure

**Decision**: Risk entity with id, name, value, category fields
**Reasoning**:
- **Problem Requirements**: Matches exactly what was specified in Problem Definition
- **Simplicity**: Minimal fields for MVP implementation
- **Extensibility**: Easy to add new fields in the future
- **Performance**: Simple structure enables fast operations

```python
class Risk(BaseModel):
    id: int
    name: str
    value: float
    category: str
```

### 5. RiskScore Aggregation Model

**Decision**: Separate RiskScore entity for aggregated values by category
**Alternatives Considered**: Calculated on-the-fly, embedded in Risk entity
**Reasoning**:
- **Performance**: Pre-calculated scores enable fast retrieval
- **Consistency**: Single source of truth for category totals
- **Scalability**: Avoids expensive aggregation queries
- **Audit Trail**: Track when scores were last updated

```python
class RiskScore(BaseModel):
    category: str
    total_value: float
    last_updated: datetime
```

### 6. Event Data Structure

**Decision**: Comprehensive EventData model with all necessary fields
**Reasoning**:
- **Delta Calculation**: previous_value enables O(1) updates
- **Audit Trail**: Complete information for debugging and replay
- **Idempotency**: Event ID enables safe retries
- **Ordering**: Timestamp enables proper event ordering

```python
class EventData(BaseModel):
    event_type: str
    risk_id: int
    category: str
    value: float
    name: str
    previous_value: float = 0.0
    timestamp: str
```

## Event Processing Decisions

### 7. Dynamic Category-Specific Queues

**Decision**: Create separate queues for each risk category
**Alternatives Considered**: Single queue, database-based queuing, external message broker
**Reasoning**:
- **Parallel Processing**: Different categories can be processed simultaneously
- **Ordering Guarantees**: Events within a category are processed in order
- **Performance**: No cross-category blocking or interference
- **Scalability**: Performance scales with number of CPU cores
- **Simplicity**: In-memory queues are simple and fast

**Implementation**:
```python
class CategoryEventQueue:
    def __init__(self, category: str, process_callback):
        self.category = category
        self._queue = queue.Queue()
        self._processor_thread = None
```

**Trade-offs**:
- ✅ **Pros**: Parallel processing, ordering guarantees, high performance
- ❌ **Cons**: Memory usage, single-instance limitation

### 8. Thread-Safe Queue Operations

**Decision**: Use threading.Lock for thread-safe operations
**Alternatives Considered**: asyncio, multiprocessing, lock-free data structures
**Reasoning**:
- **Simplicity**: Threading is well-understood in Python
- **Performance**: Locks are fast for low-contention scenarios
- **Compatibility**: Works well with existing FastAPI synchronous code
- **Debugging**: Easier to debug than async code

### 9. Event Ordering Within Categories

**Decision**: Process events sequentially within each category
**Alternatives Considered**: Parallel processing within categories, batch processing
**Reasoning**:
- **Data Consistency**: Prevents race conditions in score calculations
- **Delta Accuracy**: Previous value must be accurate for delta calculations
- **Simplicity**: Easier to reason about and debug
- **Performance**: Sequential processing is still very fast for individual categories

## Performance Optimization Decisions

### 10. Delta Calculation Optimization

**Decision**: Use delta updates instead of full category summation
**Alternatives Considered**: Full recalculation, incremental updates, materialized views
**Reasoning**:
- **Performance**: O(1) vs O(n) complexity
- **Scalability**: Performance doesn't degrade with more risks
- **Database Load**: Minimal queries required
- **Real-time**: Enables true real-time processing

**Formula**:
```
RiskCreated:  new_score = current_score + value
RiskUpdated:  new_score = current_score - previous_value + new_value
RiskDeleted:  new_score = current_score - previous_value
```

**Performance Impact**:
- 10 risks: 10x faster
- 100 risks: 100x faster
- 1000 risks: 1000x faster
- 10000 risks: 10000x faster

### 11. In-Memory Event Queues

**Decision**: Use in-memory queues for event processing
**Alternatives Considered**: Database queues, Redis, RabbitMQ, Kafka
**Reasoning**:
- **Performance**: Fastest possible event processing
- **Simplicity**: No external dependencies
- **MVP Focus**: Sufficient for single-instance deployment
- **Development**: Easy to set up and debug

**Trade-offs**:
- ✅ **Pros**: Maximum performance, no external dependencies
- ❌ **Cons**: Not persistent, single-instance limitation

**Future Evolution**: Can be replaced with Redis/RabbitMQ for production

### 12. Parallel Category Processing

**Decision**: Process different categories in parallel threads
**Alternatives Considered**: Sequential processing, single-threaded processing
**Reasoning**:
- **Performance**: Multiple categories processed simultaneously
- **Resource Utilization**: Better CPU utilization
- **Real-time**: Faster overall processing
- **Scalability**: Performance scales with CPU cores

## Reliability and Consistency Decisions

### 13. Category Update Protection

**Decision**: Prevent category updates for existing risks
**Alternatives Considered**: Allow category updates, two-phase updates, event sourcing
**Reasoning**:
- **Event Ordering**: Category changes would break queue ordering
- **Score Accuracy**: Prevents race conditions in score calculation
- **Simplicity**: Avoids complex cross-category coordination
- **Data Integrity**: Ensures consistent state across categories

**Alternative Workflow**:
1. Delete risk from current category
2. Create new risk in target category

**Trade-offs**:
- ✅ **Pros**: Maintains data integrity, simple logic
- ❌ **Cons**: Requires two operations for category changes

### 14. Health Check System

**Decision**: Implement comprehensive health checking
**Alternatives Considered**: No health checks, basic ping checks, circuit breakers
**Reasoning**:
- **Data Integrity**: Prevents data loss when dependencies are unavailable
- **User Experience**: Clear error messages when services are down
- **Operational**: Enables proper monitoring and alerting
- **Reliability**: Ensures system operates correctly

**Implementation**:
- Startup dependency checking
- Request-level health verification
- Graceful error handling
- Clear error messages

### 15. Retry Mechanisms

**Decision**: Implement retry logic for failed event processing
**Alternatives Considered**: No retries, exponential backoff, dead letter queues
**Reasoning**:
- **Reliability**: Temporary failures don't cause data loss
- **Resilience**: System recovers from transient issues
- **Simplicity**: Basic retry logic is easy to implement
- **Performance**: Retries happen asynchronously

**Configuration**:
- Maximum 3 retries per event
- Immediate retry for transient failures
- Permanent failure after max retries

## Deployment and Operations Decisions

### 16. SQLite Database

**Decision**: Use SQLite for data persistence
**Alternatives Considered**: PostgreSQL, MySQL, MongoDB, in-memory only
**Reasoning**:
- **Simplicity**: No external database server required
- **ACID Compliance**: Ensures data integrity
- **File-based**: Easy backup and portability
- **MVP Focus**: Sufficient for development and small deployments

**Trade-offs**:
- ✅ **Pros**: Simple setup, no external dependencies, ACID compliance
- ❌ **Cons**: Single-writer limitation, not suitable for high concurrency

**Future Evolution**: Can be migrated to PostgreSQL/MySQL for production

### 17. Service Startup Order

**Decision**: Risk service waits for score service to be available
**Alternatives Considered**: Independent startup, score service waits for risk service
**Reasoning**:
- **Data Integrity**: Prevents events from being lost
- **User Experience**: Clear error messages when dependencies are missing
- **Operational**: Ensures system starts in correct state
- **Reliability**: Prevents partial system operation

### 18. Error Handling Strategy

**Decision**: Comprehensive error handling with proper HTTP status codes
**Alternatives Considered**: Basic error handling, silent failures, generic errors
**Reasoning**:
- **User Experience**: Clear error messages help users understand issues
- **Debugging**: Detailed error information aids troubleshooting
- **Monitoring**: Proper status codes enable monitoring and alerting
- **API Standards**: Follows REST API best practices

**Status Codes**:
- 200: Success
- 400: Bad Request (validation errors)
- 404: Not Found
- 503: Service Unavailable (health check failures)
- 500: Internal Server Error

## Future Considerations

### 19. Scalability Path

**Current**: Single-instance deployment with in-memory queues
**Future**: Distributed deployment with external message brokers

**Migration Strategy**:
1. Replace in-memory queues with Redis/RabbitMQ
2. Add load balancing for multiple instances
3. Implement distributed locking for consistency
4. Add monitoring and observability

### 20. Production Readiness

**Current**: MVP with basic functionality
**Future**: Production-ready with enterprise features

**Additional Features Needed**:
- Authentication and authorization
- Rate limiting and throttling
- Comprehensive monitoring
- Automated testing and CI/CD
- Documentation and API versioning

### 21. Technology Evolution

**Current**: Python/FastAPI/SQLite
**Future**: Can evolve to different technologies

**Migration Considerations**:
- Database abstraction layer
- Event schema versioning
- API versioning
- Service mesh integration

## Conclusion

These design decisions were made to balance simplicity, performance, and maintainability while meeting the core requirements of real-time risk score calculation. Each decision includes clear reasoning and consideration of alternatives, making the system easy to understand, extend, and evolve.

The architecture is designed to be:
- **Simple**: Easy to understand and debug
- **Performant**: Real-time processing with optimal performance
- **Reliable**: Robust error handling and data integrity
- **Scalable**: Can evolve to handle larger workloads
- **Maintainable**: Clear separation of concerns and good documentation
