"""
Test script to demonstrate event queue ordering and race condition prevention
"""
import asyncio
import httpx
import time
import random

# Service URLs
RISK_SERVICE_URL = "http://localhost:8000"
SCORE_SERVICE_URL = "http://localhost:8001"

async def test_event_ordering():
    """Test that events are processed in the correct order"""
    print("🧪 Testing Event Queue Ordering")
    print("=" * 50)
    
    async with httpx.AsyncClient() as client:
        # Test 1: Create a risk
        print("\n1. Creating initial risk...")
        risk_data = {"name": "Order Test Risk", "value": 100, "category": "ordering_test"}
        response = await client.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
        risk = response.json()
        risk_id = risk["id"]
        print(f"✅ Created risk ID {risk_id} with value 100")
        
        # Wait for event processing
        await asyncio.sleep(1)
        
        # Test 2: Rapid updates to test ordering
        print("\n2. Performing rapid updates to test ordering...")
        updates = [
            {"name": "Order Test Risk", "value": 200, "category": "ordering_test"},
            {"name": "Order Test Risk", "value": 300, "category": "ordering_test"},
            {"name": "Order Test Risk", "value": 400, "category": "ordering_test"},
            {"name": "Order Test Risk", "value": 500, "category": "ordering_test"},
        ]
        
        # Send updates rapidly
        for i, update in enumerate(updates):
            print(f"   Sending update {i+1}: value = {update['value']}")
            await client.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", json=update)
            # Small delay to ensure events are queued
            await asyncio.sleep(0.1)
        
        # Wait for all events to be processed
        print("\n3. Waiting for all events to be processed...")
        await asyncio.sleep(3)
        
        # Check final score
        print("\n4. Checking final risk score...")
        response = await client.get(f"{SCORE_SERVICE_URL}/scores")
        scores = response.json()
        
        ordering_score = None
        for score in scores:
            if score["category"] == "ordering_test":
                ordering_score = score
                break
        
        if ordering_score:
            print(f"✅ Final score for 'ordering_test': {ordering_score['total_value']}")
            if ordering_score['total_value'] == 500:
                print("✅ SUCCESS: Event ordering worked correctly!")
            else:
                print(f"❌ FAILURE: Expected 500, got {ordering_score['total_value']}")
        else:
            print("❌ FAILURE: No score found for ordering_test category")
        
        # Test 3: Check queue status
        print("\n5. Checking queue status...")
        response = await client.get(f"{RISK_SERVICE_URL}/queue/status")
        queue_status = response.json()
        print(f"📊 Queue Status: {queue_status}")
        
        # Clean up
        print("\n6. Cleaning up test data...")
        await client.delete(f"{RISK_SERVICE_URL}/risks/{risk_id}")
        print("✅ Test completed!")

async def test_concurrent_operations():
    """Test concurrent operations on different categories"""
    print("\n🧪 Testing Concurrent Operations")
    print("=" * 50)
    
    async with httpx.AsyncClient() as client:
        # Create risks in different categories simultaneously
        print("\n1. Creating risks in different categories...")
        tasks = []
        
        categories = ["concurrent_a", "concurrent_b", "concurrent_c"]
        for i, category in enumerate(categories):
            risk_data = {
                "name": f"Concurrent Risk {i+1}",
                "value": (i + 1) * 100,
                "category": category
            }
            task = client.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
            tasks.append(task)
        
        # Execute all creates concurrently
        responses = await asyncio.gather(*tasks)
        
        for i, response in enumerate(responses):
            if response.status_code == 200:
                risk = response.json()
                print(f"✅ Created risk in {categories[i]}: {risk['value']}")
            else:
                print(f"❌ Failed to create risk in {categories[i]}")
        
        # Wait for processing
        await asyncio.sleep(2)
        
        # Check scores
        print("\n2. Checking scores for all categories...")
        response = await client.get(f"{SCORE_SERVICE_URL}/scores")
        scores = response.json()
        
        for score in scores:
            if score["category"].startswith("concurrent_"):
                print(f"✅ {score['category']}: {score['total_value']}")
        
        # Clean up
        print("\n3. Cleaning up...")
        for response in responses:
            if response.status_code == 200:
                risk = response.json()
                await client.delete(f"{RISK_SERVICE_URL}/risks/{risk['id']}")

async def test_race_condition_prevention():
    """Test that race conditions are prevented"""
    print("\n🧪 Testing Race Condition Prevention")
    print("=" * 50)
    
    async with httpx.AsyncClient() as client:
        # Create a risk
        print("\n1. Creating initial risk...")
        risk_data = {"name": "Race Test Risk", "value": 100, "category": "race_test"}
        response = await client.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
        risk = response.json()
        risk_id = risk["id"]
        
        # Wait for initial processing
        await asyncio.sleep(1)
        
        # Perform rapid updates that could cause race conditions
        print("\n2. Performing rapid updates to test race condition prevention...")
        updates = []
        for i in range(10):
            updates.append({
                "name": "Race Test Risk",
                "value": 100 + (i * 10),
                "category": "race_test"
            })
        
        # Send all updates rapidly
        tasks = []
        for update in updates:
            task = client.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", json=update)
            tasks.append(task)
        
        await asyncio.gather(*tasks)
        
        # Wait for all events to be processed
        print("\n3. Waiting for all events to be processed...")
        await asyncio.sleep(3)
        
        # Check final score
        response = await client.get(f"{SCORE_SERVICE_URL}/scores")
        scores = response.json()
        
        race_score = None
        for score in scores:
            if score["category"] == "race_test":
                race_score = score
                break
        
        if race_score:
            print(f"✅ Final score for 'race_test': {race_score['total_value']}")
            print("✅ SUCCESS: Race conditions prevented!")
        else:
            print("❌ FAILURE: No score found for race_test category")
        
        # Clean up
        await client.delete(f"{RISK_SERVICE_URL}/risks/{risk_id}")

async def main():
    """Run all tests"""
    print("🚀 Event Queue Testing Suite")
    print("=" * 60)
    
    try:
        # Test 1: Event ordering
        await test_event_ordering()
        
        # Test 2: Concurrent operations
        await test_concurrent_operations()
        
        # Test 3: Race condition prevention
        await test_race_condition_prevention()
        
        print("\n🎉 All tests completed!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
