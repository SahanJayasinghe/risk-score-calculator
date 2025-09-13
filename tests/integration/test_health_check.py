"""
Test script to verify health check functionality
Tests that risk service properly checks score service availability
"""

import requests
import time
import subprocess
import signal
import os
import sys

def test_risk_service_without_score_service():
    """Test that risk service fails to start without score service"""
    print("🧪 Testing Risk Service Startup Without Score Service")
    print("=" * 60)
    
    try:
        # Start risk service without score service
        print("1. Starting risk service (score service not running)...")
        
        # Use subprocess to start risk service and capture output
        process = subprocess.Popen(
            [sys.executable, "risk_service.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait a bit for startup
        time.sleep(3)
        
        # Check if process is still running
        if process.poll() is None:
            print("❌ Risk service started when it shouldn't have")
            process.terminate()
            return False
        else:
            print("✅ Risk service correctly failed to start")
            stdout, stderr = process.communicate()
            if "Score service is not available" in stdout or "Score service is not available" in stderr:
                print("✅ Correct error message displayed")
                return True
            else:
                print("❌ Incorrect error message")
                print(f"   Output: {stdout}")
                print(f"   Error: {stderr}")
                return False
                
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

def test_risk_service_with_score_service():
    """Test that risk service starts successfully with score service"""
    print("\n🧪 Testing Risk Service Startup With Score Service")
    print("=" * 60)
    
    try:
        # Start score service first
        print("1. Starting score service...")
        score_process = subprocess.Popen(
            [sys.executable, "score_service.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait for score service to start
        time.sleep(3)
        
        # Check if score service is running
        try:
            response = requests.get("http://localhost:8001/", timeout=5)
            if response.status_code == 200:
                print("✅ Score service is running")
            else:
                print("❌ Score service failed to start")
                score_process.terminate()
                return False
        except:
            print("❌ Score service not responding")
            score_process.terminate()
            return False
        
        # Start risk service
        print("2. Starting risk service...")
        risk_process = subprocess.Popen(
            [sys.executable, "risk_service.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait for risk service to start
        time.sleep(3)
        
        # Check if risk service is running
        try:
            response = requests.get("http://localhost:8000/", timeout=5)
            if response.status_code == 200:
                print("✅ Risk service started successfully")
                
                # Test creating a risk
                print("3. Testing risk creation...")
                risk_data = {
                    "name": "Health Test Risk",
                    "value": 100.0,
                    "category": "health_test"
                }
                
                create_response = requests.post("http://localhost:8000/risks", json=risk_data)
                if create_response.status_code == 200:
                    print("✅ Risk creation works")
                else:
                    print(f"❌ Risk creation failed: {create_response.text}")
                    return False
                
                # Clean up
                risk_process.terminate()
                score_process.terminate()
                return True
            else:
                print("❌ Risk service failed to start")
                risk_process.terminate()
                score_process.terminate()
                return False
        except:
            print("❌ Risk service not responding")
            risk_process.terminate()
            score_process.terminate()
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

def test_health_check_during_requests():
    """Test that health check works during ongoing requests"""
    print("\n🧪 Testing Health Check During Requests")
    print("=" * 60)
    
    try:
        # Start both services
        print("1. Starting both services...")
        score_process = subprocess.Popen([sys.executable, "score_service.py"])
        time.sleep(2)
        
        risk_process = subprocess.Popen([sys.executable, "risk_service.py"])
        time.sleep(2)
        
        # Verify both are running
        try:
            requests.get("http://localhost:8000/", timeout=5)
            requests.get("http://localhost:8001/", timeout=5)
            print("✅ Both services are running")
        except:
            print("❌ Services not responding")
            return False
        
        # Create a risk
        print("2. Creating a risk...")
        risk_data = {
            "name": "Health Check Risk",
            "value": 200.0,
            "category": "health_check"
        }
        
        create_response = requests.post("http://localhost:8000/risks", json=risk_data)
        if create_response.status_code != 200:
            print(f"❌ Risk creation failed: {create_response.text}")
            return False
        
        print("✅ Risk created successfully")
        
        # Stop score service
        print("3. Stopping score service...")
        score_process.terminate()
        time.sleep(2)
        
        # Try to create another risk (should fail)
        print("4. Trying to create risk without score service...")
        risk_data2 = {
            "name": "Should Fail Risk",
            "value": 300.0,
            "category": "should_fail"
        }
        
        create_response2 = requests.post("http://localhost:8000/risks", json=risk_data2)
        if create_response2.status_code == 503:
            print("✅ Risk creation correctly rejected (503 Service Unavailable)")
        else:
            print(f"❌ Risk creation should have been rejected, got status {create_response2.status_code}")
            return False
        
        # Clean up
        risk_process.terminate()
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Health Check Test Suite")
    print("=" * 60)
    print("Testing risk service health check functionality")
    print()
    
    try:
        # Test 1: Risk service without score service
        test1_passed = test_risk_service_without_score_service()
        
        # Test 2: Risk service with score service
        test2_passed = test_risk_service_with_score_service()
        
        # Test 3: Health check during requests
        test3_passed = test_health_check_during_requests()
        
        print("\n📊 Test Summary")
        print("=" * 60)
        print(f"Startup without score service: {'✅ PASS' if test1_passed else '❌ FAIL'}")
        print(f"Startup with score service: {'✅ PASS' if test2_passed else '❌ FAIL'}")
        print(f"Health check during requests: {'✅ PASS' if test3_passed else '❌ FAIL'}")
        
        if test1_passed and test2_passed and test3_passed:
            print("\n🎉 All health check tests passed!")
        else:
            print("\n⚠️ Some tests failed. Review the results above.")
            
    except KeyboardInterrupt:
        print("\n🛑 Testing interrupted by user")
    except Exception as e:
        print(f"\n❌ Testing failed with error: {e}")
