# Quick Start Guide

Get the Event-Driven Risk Score Calculation System running in 5 minutes!

## Prerequisites

- Python 3.8+
- pip (Python package installer)

## 1. Setup (2 minutes)

```bash
# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import fastapi, sqlalchemy, httpx; print('✅ Dependencies installed')"
```

## 2. Start Services (2 minutes)

**Option 1 - Start Both Services Together (Recommended):**
```bash
python run_services.py
```

**Option 2 - Start Services Individually:**
```bash
# Terminal 1 - Start Score Service
python run_score_service.py
# Wait for: INFO: Uvicorn running on http://0.0.0.0:8001

# Terminal 2 - Start Risk Service  
python run_risk_service.py
# Wait for: SUCCESS: Score service is available
```

## 3. Test the System (1 minute)

```bash
# Run the demo
python tests/integration/test_demo.py
```

Expected output:
```
✅ Risk created successfully
✅ Risk updated successfully  
✅ Risk deleted successfully
✅ Score calculated correctly
🎉 All tests passed!
```

## 4. Verify Services

```bash
# Check risk service
curl http://localhost:8000/

# Check score service  
curl http://localhost:8001/

# Check queue status
curl http://localhost:8000/queue/status
```

## 5. Create Your First Risk

```bash
curl -X POST http://localhost:8000/risks \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My First Risk",
    "value": 100.0,
    "category": "financial"
  }'
```

## 6. Check the Score

```bash
curl http://localhost:8001/scores
```

## Troubleshooting

### "Score service is not available"
- Start score service first, then risk service
- Check if port 8001 is available

### "Port already in use"
- Stop existing services: `Ctrl+C`
- Check for running processes: `tasklist | findstr python`

### "Module not found"
- Install dependencies: `pip install -r requirements.txt`

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Check [Docs/DesignDecisions.md](Docs/DesignDecisions.md) for technical details
- Run performance tests: `python test_parallel_processing.py`

## Need Help?

- Check the troubleshooting section in README.md
- Review the project log: `project_log.md`
- All test files have detailed examples

---

**Total setup time: ~5 minutes** ⏱️
