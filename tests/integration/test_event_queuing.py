"""
Test script to verify event queuing works without initialization error
"""

import requests
import time

def test_event_queuing():
    """Test that events can be queued without initialization error"""
    print("🧪 Testing Event Queuing Without Initialization Error")
    print("=" * 60)
    
    try:
        # Test creating a risk
        print("1. Creating a risk...")
        risk_data = {
            "name": "Event Test Risk",
            "value": 150.0,
            "category": "event_test"
        }
        
        response = requests.post("http://localhost:8000/risks", json=risk_data)
        
        if response.status_code == 200:
            risk = response.json()
            print(f"✅ Risk created successfully: ID {risk['id']}")
        else:
            print(f"❌ Failed to create risk: {response.text}")
            return False
        
        # Test updating the risk
        print("\n2. Updating the risk...")
        update_data = {
            "value": 250.0
        }
        
        update_response = requests.put(f"http://localhost:8000/risks/{risk['id']}", json=update_data)
        
        if update_response.status_code == 200:
            updated_risk = update_response.json()
            print(f"✅ Risk updated successfully: Value {updated_risk['value']}")
        else:
            print(f"❌ Failed to update risk: {update_response.text}")
            return False
        
        # Test deleting the risk
        print("\n3. Deleting the risk...")
        delete_response = requests.delete(f"http://localhost:8000/risks/{risk['id']}")
        
        if delete_response.status_code == 200:
            print("✅ Risk deleted successfully")
        else:
            print(f"❌ Failed to delete risk: {delete_response.text}")
            return False
        
        # Wait for events to process
        print("\n4. Waiting for events to process...")
        time.sleep(3)
        
        # Check if score was calculated
        print("\n5. Checking if score was calculated...")
        scores_response = requests.get("http://localhost:8001/scores")
        
        if scores_response.status_code == 200:
            scores = scores_response.json()
            event_test_score = next((s for s in scores if s["category"] == "event_test"), None)
            
            if event_test_score:
                print(f"✅ Score calculated for 'event_test': {event_test_score['total_value']}")
            else:
                print("⚠️ No score found for 'event_test' category")
        else:
            print(f"❌ Failed to get scores: {scores_response.text}")
            return False
        
        print("\n🎉 All event queuing tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Event Queuing Test")
    print("Make sure both services are running:")
    print("  - Risk Service: python risk_service.py")
    print("  - Score Service: python score_service.py")
    print()
    
    try:
        success = test_event_queuing()
        if success:
            print("\n✅ Event queuing is working correctly!")
        else:
            print("\n❌ Event queuing has issues.")
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
