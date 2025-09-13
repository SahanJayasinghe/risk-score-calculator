#!/usr/bin/env python3
"""
Main launcher script for both services
"""

import subprocess
import sys
import time
import signal
import os

def signal_handler(sig, frame):
    print("\nShutting down services...")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def main():
    print("🚀 Starting Event-Driven Risk Score Calculation System")
    print("=" * 60)
    
    processes = []
    
    try:
        # Start score service first
        print("1. Starting Score Service...")
        score_process = subprocess.Popen([sys.executable, "run_score_service.py"])
        processes.append(score_process)
        
        # Wait for score service to start
        print("   Waiting for score service to start...")
        time.sleep(3)
        
        # Check if score service is running
        try:
            import requests
            response = requests.get("http://localhost:8001/", timeout=5)
            if response.status_code == 200:
                print("   ✅ Score service is running")
            else:
                print("   ❌ Score service failed to start")
                return
        except:
            print("   ❌ Score service not responding")
            return
        
        # Start risk service
        print("2. Starting Risk Service...")
        risk_process = subprocess.Popen([sys.executable, "run_risk_service.py"])
        processes.append(risk_process)
        
        # Wait for risk service to start
        print("   Waiting for risk service to start...")
        time.sleep(3)
        
        # Check if risk service is running
        try:
            response = requests.get("http://localhost:8000/", timeout=5)
            if response.status_code == 200:
                print("   ✅ Risk service is running")
            else:
                print("   ❌ Risk service failed to start")
                return
        except:
            print("   ❌ Risk service not responding")
            return
        
        print("\n🎉 Both services are running!")
        print("   Risk Service: http://localhost:8000")
        print("   Score Service: http://localhost:8001")
        print("\nPress Ctrl+C to stop all services")
        
        # Wait for processes
        for process in processes:
            process.wait()
            
    except KeyboardInterrupt:
        print("\nShutting down services...")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Clean up processes
        for process in processes:
            if process.poll() is None:
                process.terminate()
                process.wait()

if __name__ == "__main__":
    main()
