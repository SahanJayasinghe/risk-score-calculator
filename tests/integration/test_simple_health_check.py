"""
Simple test to verify health check functionality
"""

import requests
import time

def test_health_check():
    """Test health check functionality"""
    print("Testing Health Check Functionality")
    print("=" * 40)
    
    # Test 1: Check if score service is running
    print("1. Checking if score service is running...")
    try:
        response = requests.get("http://localhost:8001/", timeout=5)
        if response.status_code == 200:
            print("   SUCCESS: Score service is running")
        else:
            print(f"   WARNING: Score service returned status {response.status_code}")
    except:
        print("   ERROR: Score service is not running")
        print("   Please start the score service first:")
        print("   python score_service.py")
        return False
    
    # Test 2: Start risk service (should work now)
    print("\n2. Testing risk service startup...")
    print("   (This will start the risk service in the background)")
    
    import subprocess
    import sys
    
    try:
        # Start risk service
        risk_process = subprocess.Popen([sys.executable, "risk_service.py"])
        
        # Wait for startup
        time.sleep(3)
        
        # Check if risk service is running
        try:
            response = requests.get("http://localhost:8000/", timeout=5)
            if response.status_code == 200:
                print("   SUCCESS: Risk service started successfully")
                
                # Test creating a risk
                print("\n3. Testing risk creation...")
                risk_data = {
                    "name": "Health Check Test",
                    "value": 100.0,
                    "category": "health_test"
                }
                
                create_response = requests.post("http://localhost:8000/risks", json=risk_data)
                if create_response.status_code == 200:
                    print("   SUCCESS: Risk created successfully")
                    print("   Health check is working correctly!")
                else:
                    print(f"   ERROR: Risk creation failed: {create_response.text}")
                    return False
                
                # Clean up
                risk_process.terminate()
                return True
            else:
                print(f"   ERROR: Risk service failed to start (status {response.status_code})")
                risk_process.terminate()
                return False
        except:
            print("   ERROR: Risk service not responding")
            risk_process.terminate()
            return False
            
    except Exception as e:
        print(f"   ERROR: Failed to start risk service: {e}")
        return False

if __name__ == "__main__":
    print("Health Check Test")
    print("=" * 40)
    
    try:
        success = test_health_check()
        if success:
            print("\nSUCCESS: Health check functionality is working!")
        else:
            print("\nERROR: Health check functionality has issues.")
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print(f"\nERROR: Test failed: {e}")
