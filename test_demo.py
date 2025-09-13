"""
Demo script for testing the Risk Score Calculation System
"""
import asyncio
import httpx
import time
import json

# Service URLs
RISK_SERVICE_URL = "http://localhost:8000"
SCORE_SERVICE_URL = "http://localhost:8001"

async def test_system():
    """Test the complete system functionality"""
    print("🚀 Starting Risk Score Calculation System Demo")
    print("=" * 50)
    
    async with httpx.AsyncClient() as client:
        # Test 1: Check service health
        print("\n1. Checking service health...")
        try:
            risk_health = await client.get(f"{RISK_SERVICE_URL}/health")
            score_health = await client.get(f"{SCORE_SERVICE_URL}/health")
            print(f"✅ Risk Service: {risk_health.json()}")
            print(f"✅ Score Service: {score_health.json()}")
        except Exception as e:
            print(f"❌ Service health check failed: {e}")
            return
        
        # Test 2: Create some risks
        print("\n2. Creating sample risks...")
        sample_risks = [
            {"name": "Credit Risk", "value": 100, "category": "financial"},
            {"name": "Market Risk", "value": 150, "category": "financial"},
            {"name": "Operational Risk", "value": 75, "category": "operational"},
            {"name": "Compliance Risk", "value": 200, "category": "regulatory"},
            {"name": "Technology Risk", "value": 120, "category": "operational"}
        ]
        
        created_risks = []
        for risk_data in sample_risks:
            try:
                response = await client.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
                if response.status_code == 200:
                    risk = response.json()
                    created_risks.append(risk)
                    print(f"✅ Created risk: {risk['name']} (ID: {risk['id']})")
                else:
                    print(f"❌ Failed to create risk: {response.text}")
            except Exception as e:
                print(f"❌ Error creating risk: {e}")
        
        # Wait a moment for events to be processed
        print("\n⏳ Waiting for events to be processed...")
        await asyncio.sleep(2)
        
        # Test 3: Check risk scores
        print("\n3. Checking risk scores...")
        try:
            response = await client.get(f"{SCORE_SERVICE_URL}/scores")
            if response.status_code == 200:
                scores = response.json()
                print("📊 Current Risk Scores:")
                for score in scores:
                    print(f"   {score['category']}: {score['total_value']}")
            else:
                print(f"❌ Failed to get scores: {response.text}")
        except Exception as e:
            print(f"❌ Error getting scores: {e}")
        
        # Test 4: Update a risk
        print("\n4. Updating a risk...")
        if created_risks:
            risk_to_update = created_risks[0]
            update_data = {
                "name": risk_to_update["name"],
                "value": risk_to_update["value"] + 50,  # Increase value by 50
                "category": risk_to_update["category"]
            }
            try:
                response = await client.put(
                    f"{RISK_SERVICE_URL}/risks/{risk_to_update['id']}", 
                    json=update_data
                )
                if response.status_code == 200:
                    print(f"✅ Updated risk: {risk_to_update['name']} (new value: {update_data['value']})")
                else:
                    print(f"❌ Failed to update risk: {response.text}")
            except Exception as e:
                print(f"❌ Error updating risk: {e}")
            
            # Wait for event processing
            await asyncio.sleep(1)
            
            # Check updated scores
            print("\n5. Checking updated risk scores...")
            try:
                response = await client.get(f"{SCORE_SERVICE_URL}/scores")
                if response.status_code == 200:
                    scores = response.json()
                    print("📊 Updated Risk Scores:")
                    for score in scores:
                        print(f"   {score['category']}: {score['total_value']}")
                else:
                    print(f"❌ Failed to get updated scores: {response.text}")
            except Exception as e:
                print(f"❌ Error getting updated scores: {e}")
        
        # Test 5: Delete a risk
        print("\n6. Deleting a risk...")
        if len(created_risks) > 1:
            risk_to_delete = created_risks[1]
            try:
                response = await client.delete(f"{RISK_SERVICE_URL}/risks/{risk_to_delete['id']}")
                if response.status_code == 200:
                    print(f"✅ Deleted risk: {risk_to_delete['name']}")
                else:
                    print(f"❌ Failed to delete risk: {response.text}")
            except Exception as e:
                print(f"❌ Error deleting risk: {e}")
            
            # Wait for event processing
            await asyncio.sleep(1)
            
            # Check final scores
            print("\n7. Checking final risk scores...")
            try:
                response = await client.get(f"{SCORE_SERVICE_URL}/scores")
                if response.status_code == 200:
                    scores = response.json()
                    print("📊 Final Risk Scores:")
                    for score in scores:
                        print(f"   {score['category']}: {score['total_value']}")
                else:
                    print(f"❌ Failed to get final scores: {response.text}")
            except Exception as e:
                print(f"❌ Error getting final scores: {e}")
        
        # Test 6: List all risks
        print("\n8. Listing all remaining risks...")
        try:
            response = await client.get(f"{RISK_SERVICE_URL}/risks")
            if response.status_code == 200:
                risks = response.json()
                print("📋 Remaining Risks:")
                for risk in risks:
                    print(f"   ID: {risk['id']}, Name: {risk['name']}, Value: {risk['value']}, Category: {risk['category']}")
            else:
                print(f"❌ Failed to list risks: {response.text}")
        except Exception as e:
            print(f"❌ Error listing risks: {e}")

def print_instructions():
    """Print instructions for running the demo"""
    print("\n" + "=" * 60)
    print("🎯 RISK SCORE CALCULATION SYSTEM - DEMO INSTRUCTIONS")
    print("=" * 60)
    print("\n1. Install dependencies:")
    print("   pip install -r requirements.txt")
    print("\n2. Start the Risk Score Calculation Service (Terminal 1):")
    print("   python score_service.py")
    print("\n3. Start the Risk Management Service (Terminal 2):")
    print("   python risk_service.py")
    print("\n4. Run this demo script (Terminal 3):")
    print("   python test_demo.py")
    print("\n5. Or test manually with curl:")
    print("   # Create a risk")
    print('   curl -X POST "http://localhost:8000/risks" \\')
    print('     -H "Content-Type: application/json" \\')
    print('     -d \'{"name": "Credit Risk", "value": 100, "category": "financial"}\'')
    print("\n   # Check scores")
    print('   curl "http://localhost:8001/scores"')
    print("\n" + "=" * 60)

if __name__ == "__main__":
    print_instructions()
    
    # Ask user if they want to run the demo
    response = input("\nDo you want to run the demo now? (y/n): ").lower().strip()
    if response == 'y':
        asyncio.run(test_system())
    else:
        print("Demo not run. Start the services and run this script again when ready.")
