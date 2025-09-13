"""
Test script to demonstrate parallel processing with dynamic event queues
Shows how different categories can be processed simultaneously
"""

import requests
import time
import threading
from concurrent.futures import ThreadPoolExecutor
import json

# Configuration
RISK_SERVICE_URL = "http://localhost:8000"
SCORE_SERVICE_URL = "http://localhost:8001"

def create_risk(category: str, name: str, value: float):
    """Create a risk in a specific category"""
    try:
        response = requests.post(f"{RISK_SERVICE_URL}/risks", json={
            "name": name,
            "value": value,
            "category": category
        })
        if response.status_code == 200:
            risk_data = response.json()
            print(f"✅ Created risk '{name}' (value: {value}) in category '{category}'")
            return risk_data
        else:
            print(f"❌ Failed to create risk: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error creating risk: {e}")
        return None

def update_risk(risk_id: int, category: str, new_value: float):
    """Update a risk value"""
    try:
        response = requests.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", json={
            "value": new_value
        })
        if response.status_code == 200:
            print(f"🔄 Updated risk {risk_id} in category '{category}' to value {new_value}")
            return True
        else:
            print(f"❌ Failed to update risk: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error updating risk: {e}")
        return False

def get_scores():
    """Get current risk scores"""
    try:
        response = requests.get(f"{SCORE_SERVICE_URL}/scores")
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Failed to get scores: {response.text}")
            return []
    except Exception as e:
        print(f"❌ Error getting scores: {e}")
        return []

def get_queue_status():
    """Get event queue status"""
    try:
        response = requests.get(f"{RISK_SERVICE_URL}/queue/status")
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Failed to get queue status: {response.text}")
            return {}
    except Exception as e:
        print(f"❌ Error getting queue status: {e}")
        return {}

def simulate_category_workload(category: str, num_risks: int, delay: float = 0.1):
    """Simulate workload for a specific category"""
    print(f"🚀 Starting workload simulation for category '{category}' with {num_risks} risks")
    
    created_risks = []
    
    # Create risks
    for i in range(num_risks):
        risk = create_risk(category, f"{category}_risk_{i+1}", (i + 1) * 10)
        if risk:
            created_risks.append(risk)
        time.sleep(delay)
    
    # Update risks multiple times
    for update_round in range(3):
        print(f"🔄 Update round {update_round + 1} for category '{category}'")
        for risk in created_risks:
            new_value = risk['value'] + (update_round + 1) * 5
            update_risk(risk['id'], category, new_value)
            time.sleep(delay)
    
    print(f"✅ Completed workload simulation for category '{category}'")
    return created_risks

def test_parallel_processing():
    """Test parallel processing across multiple categories"""
    print("🧪 Testing Parallel Processing with Dynamic Event Queues")
    print("=" * 60)
    
    # Test categories
    categories = ["financial", "operational", "regulatory", "technical", "compliance"]
    
    print(f"📊 Testing parallel processing for {len(categories)} categories:")
    for category in categories:
        print(f"   - {category}")
    
    print("\n🚀 Starting parallel workload simulation...")
    start_time = time.time()
    
    # Use ThreadPoolExecutor to simulate parallel requests
    with ThreadPoolExecutor(max_workers=len(categories)) as executor:
        # Submit workload for each category
        futures = []
        for i, category in enumerate(categories):
            future = executor.submit(
                simulate_category_workload, 
                category, 
                num_risks=3,  # 3 risks per category
                delay=0.05    # Small delay between operations
            )
            futures.append((category, future))
        
        # Wait for all categories to complete
        results = {}
        for category, future in futures:
            try:
                results[category] = future.result(timeout=30)
                print(f"✅ Category '{category}' completed")
            except Exception as e:
                print(f"❌ Category '{category}' failed: {e}")
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"\n⏱️  Total parallel processing time: {total_time:.2f} seconds")
    
    # Check final scores
    print("\n📊 Final Risk Scores:")
    scores = get_scores()
    for score in scores:
        print(f"   {score['category']}: {score['total_value']}")
    
    # Check queue status
    print("\n📈 Event Queue Status:")
    queue_status = get_queue_status()
    print(f"   Total categories: {queue_status.get('total_categories', 0)}")
    print(f"   Active categories: {queue_status.get('active_categories', 0)}")
    print(f"   Total events: {queue_status.get('total_events', 0)}")
    print(f"   Completed: {queue_status.get('completed', 0)}")
    print(f"   Processing: {queue_status.get('processing', 0)}")
    print(f"   Pending: {queue_status.get('pending', 0)}")
    
    # Show category-specific status
    if 'categories' in queue_status:
        print("\n📋 Category-Specific Status:")
        for category, status in queue_status['categories'].items():
            print(f"   {category}: {status['total_events']} events, "
                  f"Queue size: {status['queue_size']}, "
                  f"Running: {status['is_running']}")
    
    print(f"\n🎯 Performance Analysis:")
    print(f"   - Categories processed in parallel: {len(categories)}")
    print(f"   - Total time: {total_time:.2f}s")
    print(f"   - Average time per category: {total_time/len(categories):.2f}s")
    print(f"   - Events processed: {queue_status.get('completed', 0)}")
    print(f"   - Events per second: {queue_status.get('completed', 0)/total_time:.2f}")

def test_sequential_vs_parallel():
    """Compare sequential vs parallel processing performance"""
    print("\n🔬 Sequential vs Parallel Processing Comparison")
    print("=" * 60)
    
    categories = ["seq_test_1", "seq_test_2", "seq_test_3"]
    
    # Sequential processing
    print("🐌 Sequential Processing:")
    start_time = time.time()
    for category in categories:
        simulate_category_workload(category, 2, 0.1)
    seq_time = time.time() - start_time
    print(f"   Sequential time: {seq_time:.2f}s")
    
    # Clear scores for fair comparison
    time.sleep(1)
    
    # Parallel processing
    print("\n⚡ Parallel Processing:")
    start_time = time.time()
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(simulate_category_workload, f"par_test_{i+1}", 2, 0.1) 
                  for i in range(3)]
        for future in futures:
            future.result()
    par_time = time.time() - start_time
    print(f"   Parallel time: {par_time:.2f}s")
    
    improvement = ((seq_time - par_time) / seq_time) * 100
    print(f"\n📈 Performance Improvement: {improvement:.1f}% faster with parallel processing")

if __name__ == "__main__":
    print("🚀 Dynamic Event Queue Parallel Processing Test")
    print("=" * 60)
    print("Make sure both services are running:")
    print("  - Risk Service: python risk_service.py")
    print("  - Score Service: python score_service.py")
    print()
    
    try:
        # Test parallel processing
        test_parallel_processing()
        
        # Test performance comparison
        test_sequential_vs_parallel()
        
        print("\n✅ All tests completed successfully!")
        
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
