# Project Structure

## Overview

The project has been reorganized into a clean, logical structure following Python best practices.

## Directory Structure

```
risk_score_calculator_sample_1/
├── src/                           # Source code
│   ├── __init__.py
│   ├── models/                    # Data models and database
│   │   └── __init__.py           # Contains all model definitions
│   ├── services/                  # Microservices
│   │   ├── __init__.py
│   │   ├── risk_service.py       # Risk Management Service
│   │   └── score_service.py      # Risk Score Calculation Service
│   └── utils/                     # Utility modules
│       ├── __init__.py
│       ├── dynamic_event_queue.py # Dynamic event queue system
│       ├── event_queue.py         # Legacy event queue
│       └── health_checker.py      # Service health checking
├── tests/                         # Test suite
│   ├── __init__.py
│   ├── unit/                      # Unit tests (future)
│   ├── integration/               # Integration tests
│   │   ├── __init__.py
│   │   ├── test_demo.py          # End-to-end demo
│   │   ├── test_parallel_processing.py
│   │   ├── test_health_check.py
│   │   ├── test_category_protection.py
│   │   ├── test_event_queuing.py
│   │   ├── test_problem_definition_compliance.py
│   │   └── ... (other test files)
│   └── performance/               # Performance tests (future)
├── scripts/                       # Utility scripts
│   └── optimization_demo.py      # Performance optimization demo
├── data/                          # Database files (gitignored)
│   ├── README.md                 # Data directory documentation
│   ├── risks.db                  # Risk database
│   └── scores.db                 # Score database
├── Docs/                          # Documentation
│   ├── ProblemDefinition.md
│   ├── FeasibilityStudy.md
│   ├── ArchitectureDiagram.md
│   ├── DesignDecisions.md
│   ├── DynamicQueueOptimization.md
│   ├── CategoryUpdateProtection.md
│   ├── ProblemDefinitionCompliance.md
│   └── architecture.mmd
├── run_services.py               # Main launcher (both services)
├── run_risk_service.py           # Risk service launcher
├── run_score_service.py          # Score service launcher
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
├── README.md                     # Main documentation
├── QUICKSTART.md                 # Quick start guide
├── PROJECT_STRUCTURE.md          # This file
└── project_log.md                # Development log
```

## How to Run with New Structure

### Option 1: Use Launcher Scripts (Recommended)

```bash
# Start both services
python run_services.py

# Or start individually
python run_score_service.py    # Start score service first
python run_risk_service.py     # Start risk service second
```

### Option 2: Direct Python Execution

```bash
# From project root
python -m src.services.score_service
python -m src.services.risk_service
```

### Option 3: Using PYTHONPATH

```bash
# Set Python path and run
set PYTHONPATH=%PYTHONPATH%;src
python src/services/score_service.py
python src/services/risk_service.py
```

## Benefits of New Structure

### 1. **Clear Separation of Concerns**
- `src/models/` - Data layer
- `src/services/` - Business logic layer
- `src/utils/` - Shared utilities
- `tests/` - Test layer

### 2. **Better Maintainability**
- Related code is grouped together
- Easy to find specific functionality
- Clear import paths
- Modular design

### 3. **Scalability**
- Easy to add new services
- Clear test organization
- Separate utility modules
- Future package structure

### 4. **Professional Standards**
- Follows Python packaging conventions
- Proper `__init__.py` files
- Clear module boundaries
- Industry best practices

### 5. **Data Organization**
- `data/` directory for all database files
- Database files are gitignored for security
- Clean separation of data from code
- Easy backup and maintenance

## Migration Notes

### Import Changes
- Old: `from models import ...`
- New: `from models import ...` (same, but from src/models/)

### Service Execution
- Old: `python risk_service.py`
- New: `python run_risk_service.py`

### Test Execution
- Old: `python test_demo.py`
- New: `python tests/integration/test_demo.py`

## Future Enhancements

### Planned Additions
- `tests/unit/` - Unit tests for individual components
- `tests/performance/` - Performance and load tests
- `src/api/` - API layer separation
- `src/config/` - Configuration management
- `docker/` - Docker configuration
- `deploy/` - Deployment scripts

### Package Structure Evolution
```
src/
├── api/           # API layer
├── core/          # Core business logic
├── models/        # Data models
├── services/      # Microservices
├── utils/         # Utilities
└── config/        # Configuration
```

## Development Workflow

1. **Code Changes**: Edit files in `src/`
2. **Testing**: Run tests from `tests/`
3. **Documentation**: Update files in `Docs/`
4. **Scripts**: Add utilities to `scripts/`
5. **Deployment**: Use launcher scripts

This structure provides a solid foundation for future development and maintains clean separation of concerns while following Python best practices.
