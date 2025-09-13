"""
Test script to verify category update protection
Ensures that category updates are properly rejected to maintain event-driven logic integrity
"""

import requests
import json

# Configuration
RISK_SERVICE_URL = "http://localhost:8000"

def test_category_update_protection():
    """Test that category updates are properly rejected"""
    print("🛡️ Testing Category Update Protection")
    print("=" * 50)
    
    try:
        # Create a risk in a specific category
        risk_data = {
            "name": "Test Risk",
            "value": 100.0,
            "category": "financial"
        }
        
        print("1. Creating risk in 'financial' category...")
        create_response = requests.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
        
        if create_response.status_code != 200:
            print(f"❌ Failed to create risk: {create_response.text}")
            return False
        
        risk = create_response.json()
        risk_id = risk["id"]
        print(f"✅ Created risk {risk_id} in category '{risk['category']}'")
        
        # Try to update the category (should be rejected)
        print("\n2. Attempting to update category to 'operational'...")
        update_data = {
            "category": "operational"
        }
        
        update_response = requests.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", json=update_data)
        
        if update_response.status_code == 400:
            print("✅ Category update correctly rejected with 400 status")
            error_detail = update_response.json().get("detail", "")
            print(f"   Error message: {error_detail}")
            
            if "Category updates are not allowed" in error_detail:
                print("✅ Correct error message provided")
            else:
                print("❌ Error message doesn't mention category restriction")
                return False
        else:
            print(f"❌ Category update should have been rejected, got status {update_response.status_code}")
            print(f"   Response: {update_response.text}")
            return False
        
        # Verify the risk still has the original category
        print("\n3. Verifying risk category was not changed...")
        get_response = requests.get(f"{RISK_SERVICE_URL}/risks/{risk_id}")
        
        if get_response.status_code == 200:
            updated_risk = get_response.json()
            if updated_risk["category"] == "financial":
                print("✅ Risk category remains 'financial' (unchanged)")
            else:
                print(f"❌ Risk category was changed to '{updated_risk['category']}'")
                return False
        else:
            print(f"❌ Failed to get risk: {get_response.text}")
            return False
        
        # Test that other fields can still be updated
        print("\n4. Testing that other fields can still be updated...")
        other_update_data = {
            "name": "Updated Risk Name",
            "value": 150.0
        }
        
        other_update_response = requests.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", json=other_update_data)
        
        if other_update_response.status_code == 200:
            updated_risk = other_update_response.json()
            if (updated_risk["name"] == "Updated Risk Name" and 
                updated_risk["value"] == 150.0 and 
                updated_risk["category"] == "financial"):
                print("✅ Other fields updated successfully, category unchanged")
            else:
                print("❌ Other field updates failed or category was changed")
                return False
        else:
            print(f"❌ Other field updates failed: {other_update_response.text}")
            return False
        
        # Test updating with same category (should be allowed)
        print("\n5. Testing update with same category (should be allowed)...")
        same_category_update = {
            "category": "financial",  # Same category
            "value": 200.0
        }
        
        same_category_response = requests.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", json=same_category_update)
        
        if same_category_response.status_code == 200:
            print("✅ Update with same category allowed")
        else:
            print(f"❌ Update with same category should be allowed, got status {same_category_response.status_code}")
            return False
        
        print("\n🎉 All category protection tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

def test_category_update_workflow():
    """Test the recommended workflow for changing risk category"""
    print("\n🔄 Testing Recommended Category Change Workflow")
    print("=" * 50)
    
    try:
        # Create a risk
        risk_data = {
            "name": "Workflow Test Risk",
            "value": 75.0,
            "category": "regulatory"
        }
        
        print("1. Creating risk in 'regulatory' category...")
        create_response = requests.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
        
        if create_response.status_code != 200:
            print(f"❌ Failed to create risk: {create_response.text}")
            return False
        
        risk = create_response.json()
        risk_id = risk["id"]
        print(f"✅ Created risk {risk_id}")
        
        # Get current scores
        print("\n2. Getting current scores...")
        scores_response = requests.get("http://localhost:8001/scores")
        if scores_response.status_code == 200:
            scores = {s["category"]: s["total_value"] for s in scores_response.json()}
            print(f"   Regulatory score: {scores.get('regulatory', 0)}")
            print(f"   Operational score: {scores.get('operational', 0)}")
        
        # Delete the risk
        print("\n3. Deleting risk from 'regulatory' category...")
        delete_response = requests.delete(f"{RISK_SERVICE_URL}/risks/{risk_id}")
        
        if delete_response.status_code != 200:
            print(f"❌ Failed to delete risk: {delete_response.text}")
            return False
        
        print("✅ Risk deleted successfully")
        
        # Wait for event processing
        import time
        time.sleep(2)
        
        # Create new risk in different category
        print("\n4. Creating new risk in 'operational' category...")
        new_risk_data = {
            "name": "Workflow Test Risk (Moved)",
            "value": 75.0,
            "category": "operational"
        }
        
        new_create_response = requests.post(f"{RISK_SERVICE_URL}/risks", json=new_risk_data)
        
        if new_create_response.status_code != 200:
            print(f"❌ Failed to create new risk: {new_create_response.text}")
            return False
        
        new_risk = new_create_response.json()
        print(f"✅ Created new risk {new_risk['id']} in 'operational' category")
        
        # Wait for event processing
        time.sleep(2)
        
        # Check updated scores
        print("\n5. Checking updated scores...")
        final_scores_response = requests.get("http://localhost:8001/scores")
        if final_scores_response.status_code == 200:
            final_scores = {s["category"]: s["total_value"] for s in final_scores_response.json()}
            print(f"   Regulatory score: {final_scores.get('regulatory', 0)}")
            print(f"   Operational score: {final_scores.get('operational', 0)}")
            
            # Verify the value moved from regulatory to operational
            if (final_scores.get('regulatory', 0) == 0 and 
                final_scores.get('operational', 0) == 75.0):
                print("✅ Value successfully moved from regulatory to operational")
                return True
            else:
                print("❌ Value did not move correctly between categories")
                return False
        else:
            print("❌ Failed to get final scores")
            return False
        
    except Exception as e:
        print(f"❌ Workflow test failed with error: {e}")
        return False

if __name__ == "__main__":
    print("🛡️ Category Update Protection Test Suite")
    print("=" * 60)
    print("Testing that category updates are properly rejected")
    print("to maintain event-driven logic integrity")
    print()
    
    try:
        # Test category protection
        protection_passed = test_category_update_protection()
        
        # Test recommended workflow
        workflow_passed = test_category_update_workflow()
        
        print("\n📊 Test Summary")
        print("=" * 60)
        print(f"Category Protection: {'✅ PASS' if protection_passed else '❌ FAIL'}")
        print(f"Workflow Test: {'✅ PASS' if workflow_passed else '❌ FAIL'}")
        
        if protection_passed and workflow_passed:
            print("\n🎉 All tests passed! Category protection is working correctly.")
        else:
            print("\n⚠️ Some tests failed. Review the results above.")
            
    except KeyboardInterrupt:
        print("\n🛑 Testing interrupted by user")
    except Exception as e:
        print(f"\n❌ Testing failed with error: {e}")
