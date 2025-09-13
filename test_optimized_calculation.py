"""
Test script to demonstrate the optimized risk score calculation
"""
import asyncio
import httpx
import time

# Service URLs
RISK_SERVICE_URL = "http://localhost:8000"
SCORE_SERVICE_URL = "http://localhost:8001"

async def test_optimized_calculation():
    """Test the optimized risk score calculation"""
    print("⚡ Testing Optimized Risk Score Calculation")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        # Test 1: Create a risk
        print("\n1. Creating initial risk...")
        risk_data = {"name": "Optimized Test", "value": 100, "category": "optimized_test"}
        response = await client.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
        risk = response.json()
        risk_id = risk["id"]
        print(f"✅ Created risk ID {risk_id} with value 100")
        
        # Wait for event processing
        await asyncio.sleep(2)
        
        # Check initial score
        response = await client.get(f"{SCORE_SERVICE_URL}/scores")
        scores = response.json()
        initial_score = None
        for score in scores:
            if score["category"] == "optimized_test":
                initial_score = score["total_value"]
                break
        
        print(f"📊 Initial score: {initial_score}")
        
        # Test 2: Update the risk multiple times
        print("\n2. Performing multiple updates to test optimization...")
        updates = [
            {"name": "Optimized Test", "value": 200, "category": "optimized_test"},
            {"name": "Optimized Test", "value": 300, "category": "optimized_test"},
            {"name": "Optimized Test", "value": 400, "category": "optimized_test"},
            {"name": "Optimized Test", "value": 500, "category": "optimized_test"},
        ]
        
        for i, update in enumerate(updates):
            print(f"   Update {i+1}: {update['value']}")
            await client.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", json=update)
            await asyncio.sleep(0.5)  # Small delay to see processing
        
        # Wait for all events to be processed
        await asyncio.sleep(3)
        
        # Check final score
        print("\n3. Checking final score...")
        response = await client.get(f"{SCORE_SERVICE_URL}/scores")
        scores = response.json()
        
        final_score = None
        for score in scores:
            if score["category"] == "optimized_test":
                final_score = score["total_value"]
                break
        
        print(f"📊 Final score: {final_score}")
        
        if final_score == 500:
            print("✅ SUCCESS: Optimized calculation worked correctly!")
        else:
            print(f"❌ FAILURE: Expected 500, got {final_score}")
        
        # Test 3: Performance comparison
        print("\n4. Performance test - rapid updates...")
        start_time = time.time()
        
        # Perform 10 rapid updates
        for i in range(10):
            update_data = {
                "name": "Optimized Test",
                "value": 500 + (i * 10),
                "category": "optimized_test"
            }
            await client.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", json=update_data)
        
        # Wait for processing
        await asyncio.sleep(2)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        print(f"⚡ Processed 10 updates in {processing_time:.2f} seconds")
        print(f"⚡ Average time per update: {processing_time/10:.3f} seconds")
        
        # Check final score
        response = await client.get(f"{SCORE_SERVICE_URL}/scores")
        scores = response.json()
        
        final_score = None
        for score in scores:
            if score["category"] == "optimized_test":
                final_score = score["total_value"]
                break
        
        print(f"📊 Final score after 10 updates: {final_score}")
        
        # Test 4: Queue status
        print("\n5. Checking queue status...")
        response = await client.get(f"{RISK_SERVICE_URL}/queue/status")
        queue_status = response.json()
        print(f"📊 Queue Status: {queue_status}")
        
        # Clean up
        print("\n6. Cleaning up...")
        await client.delete(f"{RISK_SERVICE_URL}/risks/{risk_id}")
        print("✅ Test completed!")

async def test_delta_calculation():
    """Test the delta calculation logic"""
    print("\n🧮 Testing Delta Calculation Logic")
    print("=" * 50)
    
    async with httpx.AsyncClient() as client:
        # Create multiple risks in same category
        print("\n1. Creating multiple risks in same category...")
        risks = []
        for i in range(3):
            risk_data = {
                "name": f"Delta Test {i+1}",
                "value": (i + 1) * 100,
                "category": "delta_test"
            }
            response = await client.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
            risk = response.json()
            risks.append(risk)
            print(f"   Created risk {i+1}: {risk['value']}")
        
        # Wait for processing
        await asyncio.sleep(2)
        
        # Check initial total
        response = await client.get(f"{SCORE_SERVICE_URL}/scores")
        scores = response.json()
        
        initial_total = None
        for score in scores:
            if score["category"] == "delta_test":
                initial_total = score["total_value"]
                break
        
        print(f"📊 Initial total: {initial_total} (expected: 600)")
        
        # Update one risk
        print("\n2. Updating one risk...")
        update_data = {
            "name": "Delta Test 1",
            "value": 500,  # Changed from 100 to 500
            "category": "delta_test"
        }
        await client.put(f"{RISK_SERVICE_URL}/risks/{risks[0]['id']}", json=update_data)
        
        # Wait for processing
        await asyncio.sleep(2)
        
        # Check updated total
        response = await client.get(f"{SCORE_SERVICE_URL}/scores")
        scores = response.json()
        
        updated_total = None
        for score in scores:
            if score["category"] == "delta_test":
                updated_total = score["total_value"]
                break
        
        print(f"📊 Updated total: {updated_total} (expected: 1000)")
        print(f"📊 Delta: {updated_total - initial_total} (expected: 400)")
        
        if updated_total == 1000:
            print("✅ SUCCESS: Delta calculation worked correctly!")
        else:
            print(f"❌ FAILURE: Expected 1000, got {updated_total}")
        
        # Clean up
        print("\n3. Cleaning up...")
        for risk in risks:
            await client.delete(f"{RISK_SERVICE_URL}/risks/{risk['id']}")

async def main():
    """Run all tests"""
    print("🚀 Optimized Risk Score Calculation Test Suite")
    print("=" * 70)
    
    try:
        # Test 1: Basic optimization
        await test_optimized_calculation()
        
        # Test 2: Delta calculation
        await test_delta_calculation()
        
        print("\n🎉 All optimization tests completed!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
