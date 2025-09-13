#!/usr/bin/env python3
"""
Launcher script for Risk Management Service
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the service
from services.risk_service import app
import uvicorn

if __name__ == "__main__":
    print("Starting Risk Management Service...")
    print("Checking score service dependency...")
    
    # Initialize health checker and wait for score service
    from utils.health_checker import initialize_health_checker
    
    if not initialize_health_checker():
        print("ERROR: Failed to start: Score service is not available")
        print("   Please start the score service first:")
        print("   python run_score_service.py")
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
