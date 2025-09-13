#!/usr/bin/env python3
"""
Launcher script for Risk Score Calculation Service
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the service
from services.score_service import app
import uvicorn

if __name__ == "__main__":
    print("Starting Risk Score Calculation Service on http://localhost:8001")
    
    # Initialize dynamic event processor with parallel processing
    from utils.dynamic_event_queue import initialize_dynamic_event_processor, stop_dynamic_event_processor
    from services.score_service import process_event
    
    initialize_dynamic_event_processor(process_event, max_workers=10)
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=8001)
    except KeyboardInterrupt:
        print("\nRisk Score Calculation Service stopped")
    except Exception as e:
        print(f"ERROR: Risk Score Calculation Service failed: {e}")
        sys.exit(1)
    finally:
        stop_dynamic_event_processor()
