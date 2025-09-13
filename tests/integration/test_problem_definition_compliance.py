"""
Comprehensive Test for Problem Definition Compliance
Tests all requirements and considerations from ProblemDefinition.md
"""

import requests
import time
import threading
import json
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any

# Configuration
RISK_SERVICE_URL = "http://localhost:8000"
SCORE_SERVICE_URL = "http://localhost:8001"

class ProblemDefinitionTester:
    def __init__(self):
        self.test_results = {}
        self.risks_created = []
        self.scores_before = {}
        self.scores_after = {}
        
    def log_test(self, test_name: str, passed: bool, details: str = ""):
        """Log test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"    Details: {details}")
        self.test_results[test_name] = {"passed": passed, "details": details}
        print()

    def test_health_checks(self):
        """Test that both services are running"""
        print("🏥 Testing Service Health Checks")
        print("=" * 50)
        
        try:
            # Test Risk Service
            risk_response = requests.get(f"{RISK_SERVICE_URL}/")
            risk_healthy = risk_response.status_code == 200
            self.log_test("Risk Service Health", risk_healthy, 
                         f"Status: {risk_response.status_code}")
            
            # Test Score Service
            score_response = requests.get(f"{SCORE_SERVICE_URL}/")
            score_healthy = score_response.status_code == 200
            self.log_test("Score Service Health", score_healthy,
                         f"Status: {score_response.status_code}")
            
            return risk_healthy and score_healthy
        except Exception as e:
            self.log_test("Service Health", False, f"Error: {e}")
            return False

    def test_risk_entity_creation(self):
        """Test Risk entity creation with required fields"""
        print("📋 Testing Risk Entity Creation")
        print("=" * 50)
        
        try:
            # Test creating risk with all required fields
            risk_data = {
                "name": "Test Risk",
                "value": 100.0,
                "category": "financial"
            }
            
            response = requests.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
            success = response.status_code == 200
            
            if success:
                risk = response.json()
                self.risks_created.append(risk)
                
                # Verify all required fields are present
                has_id = "id" in risk
                has_name = risk.get("name") == "Test Risk"
                has_value = risk.get("value") == 100.0
                has_category = risk.get("category") == "financial"
                
                all_fields_present = has_id and has_name and has_value and has_category
                self.log_test("Risk Entity Fields", all_fields_present,
                             f"ID: {has_id}, Name: {has_name}, Value: {has_value}, Category: {has_category}")
                
                return success and all_fields_present
            else:
                self.log_test("Risk Creation", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Risk Creation", False, f"Error: {e}")
            return False

    def test_risk_score_aggregation(self):
        """Test RiskScore aggregation by category"""
        print("📊 Testing RiskScore Aggregation by Category")
        print("=" * 50)
        
        try:
            # Create multiple risks in different categories
            categories = ["financial", "operational", "regulatory"]
            expected_totals = {}
            
            for category in categories:
                # Create 3 risks per category
                category_total = 0
                for i in range(3):
                    risk_data = {
                        "name": f"{category}_risk_{i+1}",
                        "value": (i + 1) * 10,  # 10, 20, 30
                        "category": category
                    }
                    response = requests.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
                    if response.status_code == 200:
                        risk = response.json()
                        self.risks_created.append(risk)
                        category_total += risk["value"]
                
                expected_totals[category] = category_total  # 60 for each category
            
            # Wait for events to process
            time.sleep(2)
            
            # Check risk scores
            response = requests.get(f"{SCORE_SERVICE_URL}/scores")
            success = response.status_code == 200
            
            if success:
                scores = response.json()
                score_dict = {score["category"]: score["total_value"] for score in scores}
                
                # Verify each category has correct total
                all_correct = True
                for category in categories:
                    expected = expected_totals[category]
                    actual = score_dict.get(category, 0)
                    correct = abs(actual - expected) < 0.01  # Allow for floating point precision
                    all_correct = all_correct and correct
                    
                    self.log_test(f"Category {category} Total", correct,
                                 f"Expected: {expected}, Actual: {actual}")
                
                self.log_test("RiskScore Aggregation", all_correct,
                             f"All categories have correct totals")
                return success and all_correct
            else:
                self.log_test("RiskScore Retrieval", False, f"HTTP {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("RiskScore Aggregation", False, f"Error: {e}")
            return False

    def test_event_driven_updates(self):
        """Test that risk updates trigger automatic score recalculation"""
        print("🔄 Testing Event-Driven Updates")
        print("=" * 50)
        
        try:
            # Get initial scores
            response = requests.get(f"{SCORE_SERVICE_URL}/scores")
            if response.status_code != 200:
                self.log_test("Event-Driven Updates", False, "Failed to get initial scores")
                return False
                
            initial_scores = {score["category"]: score["total_value"] for score in response.json()}
            
            # Update a risk
            if self.risks_created:
                risk = self.risks_created[0]
                old_value = risk["value"]
                new_value = old_value + 50
                
                update_response = requests.put(f"{RISK_SERVICE_URL}/risks/{risk['id']}", 
                                             json={"value": new_value})
                
                if update_response.status_code != 200:
                    self.log_test("Event-Driven Updates", False, "Failed to update risk")
                    return False
                
                # Wait for event processing
                time.sleep(2)
                
                # Check if score was updated
                response = requests.get(f"{SCORE_SERVICE_URL}/scores")
                if response.status_code != 200:
                    self.log_test("Event-Driven Updates", False, "Failed to get updated scores")
                    return False
                
                updated_scores = {score["category"]: score["total_value"] for score in response.json()}
                category = risk["category"]
                
                expected_change = new_value - old_value
                actual_change = updated_scores.get(category, 0) - initial_scores.get(category, 0)
                
                # Check if score changed by expected amount (using delta calculation)
                correct_change = abs(actual_change - expected_change) < 0.01
                
                self.log_test("Event-Driven Updates", correct_change,
                             f"Expected change: {expected_change}, Actual change: {actual_change}")
                
                return correct_change
            else:
                self.log_test("Event-Driven Updates", False, "No risks available for testing")
                return False
                
        except Exception as e:
            self.log_test("Event-Driven Updates", False, f"Error: {e}")
            return False

    def test_event_driven_architecture(self):
        """Test that the system uses event-driven architecture"""
        print("⚡ Testing Event-Driven Architecture")
        print("=" * 50)
        
        try:
            # Check if events are being queued
            response = requests.get(f"{RISK_SERVICE_URL}/queue/status")
            if response.status_code != 200:
                self.log_test("Event Queue Status", False, "Queue status endpoint not available")
                return False
            
            queue_status = response.json()
            has_events = queue_status.get("total_events", 0) > 0
            has_categories = queue_status.get("total_categories", 0) > 0
            
            self.log_test("Event Queue Status", has_events,
                         f"Total events: {queue_status.get('total_events', 0)}")
            
            self.log_test("Category Queues", has_categories,
                         f"Total categories: {queue_status.get('total_categories', 0)}")
            
            # Test parallel processing by creating events in multiple categories simultaneously
            categories = ["test_parallel_1", "test_parallel_2", "test_parallel_3"]
            
            def create_risk_in_category(category):
                risk_data = {
                    "name": f"parallel_test_{category}",
                    "value": 25.0,
                    "category": category
                }
                return requests.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
            
            # Create risks in parallel
            start_time = time.time()
            with ThreadPoolExecutor(max_workers=3) as executor:
                futures = [executor.submit(create_risk_in_category, cat) for cat in categories]
                results = [future.result() for future in futures]
            
            parallel_time = time.time() - start_time
            
            # Check if all requests succeeded
            all_success = all(r.status_code == 200 for r in results)
            self.log_test("Parallel Event Processing", all_success,
                         f"All {len(results)} parallel requests succeeded")
            
            # Wait for processing
            time.sleep(2)
            
            # Verify scores were calculated
            response = requests.get(f"{SCORE_SERVICE_URL}/scores")
            if response.status_code == 200:
                scores = response.json()
                parallel_categories = [s["category"] for s in scores if s["category"] in categories]
                has_parallel_scores = len(parallel_categories) == len(categories)
                
                self.log_test("Parallel Score Calculation", has_parallel_scores,
                             f"Categories with scores: {parallel_categories}")
                
                return has_events and has_categories and all_success and has_parallel_scores
            else:
                self.log_test("Parallel Score Calculation", False, "Failed to get scores")
                return False
                
        except Exception as e:
            self.log_test("Event-Driven Architecture", False, f"Error: {e}")
            return False

    def test_persistent_storage(self):
        """Test that data is stored persistently"""
        print("💾 Testing Persistent Storage")
        print("=" * 50)
        
        try:
            # Get current risks and scores
            risks_response = requests.get(f"{RISK_SERVICE_URL}/risks")
            scores_response = requests.get(f"{SCORE_SERVICE_URL}/scores")
            
            if risks_response.status_code != 200 or scores_response.status_code != 200:
                self.log_test("Persistent Storage", False, "Failed to retrieve data")
                return False
            
            risks_count = len(risks_response.json())
            scores_count = len(scores_response.json())
            
            has_risks = risks_count > 0
            has_scores = scores_count > 0
            
            self.log_test("Risk Persistence", has_risks, f"Stored risks: {risks_count}")
            self.log_test("Score Persistence", has_scores, f"Stored scores: {scores_count}")
            
            return has_risks and has_scores
            
        except Exception as e:
            self.log_test("Persistent Storage", False, f"Error: {e}")
            return False

    def test_eventual_consistency(self):
        """Test eventual consistency between updates and scores"""
        print("🔄 Testing Eventual Consistency")
        print("=" * 50)
        
        try:
            # Create a risk and immediately check score
            risk_data = {
                "name": "consistency_test",
                "value": 100.0,
                "category": "consistency_test"
            }
            
            # Create risk
            create_response = requests.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
            if create_response.status_code != 200:
                self.log_test("Eventual Consistency", False, "Failed to create risk")
                return False
            
            # Check score immediately (should be 0 or 100 depending on processing speed)
            immediate_response = requests.get(f"{SCORE_SERVICE_URL}/scores")
            if immediate_response.status_code != 200:
                self.log_test("Eventual Consistency", False, "Failed to get immediate scores")
                return False
            
            immediate_scores = {s["category"]: s["total_value"] for s in immediate_response.json()}
            immediate_value = immediate_scores.get("consistency_test", 0)
            
            # Wait for eventual consistency
            time.sleep(3)
            
            # Check score after waiting
            final_response = requests.get(f"{SCORE_SERVICE_URL}/scores")
            if final_response.status_code != 200:
                self.log_test("Eventual Consistency", False, "Failed to get final scores")
                return False
            
            final_scores = {s["category"]: s["total_value"] for s in final_response.json()}
            final_value = final_scores.get("consistency_test", 0)
            
            # Score should eventually be 100
            eventually_consistent = abs(final_value - 100.0) < 0.01
            
            self.log_test("Eventual Consistency", eventually_consistent,
                         f"Immediate: {immediate_value}, Final: {final_value}")
            
            return eventually_consistent
            
        except Exception as e:
            self.log_test("Eventual Consistency", False, f"Error: {e}")
            return False

    def test_event_guarantees(self):
        """Test event processing guarantees (at-least-once vs exactly-once)"""
        print("🎯 Testing Event Processing Guarantees")
        print("=" * 50)
        
        try:
            # Test at-least-once delivery by creating multiple events rapidly
            risk_data = {
                "name": "guarantee_test",
                "value": 50.0,
                "category": "guarantee_test"
            }
            
            # Create risk
            create_response = requests.post(f"{RISK_SERVICE_URL}/risks", json=risk_data)
            if create_response.status_code != 200:
                self.log_test("Event Guarantees", False, "Failed to create risk")
                return False
            
            # Update the same risk multiple times rapidly
            risk_id = create_response.json()["id"]
            expected_total = 50.0
            
            for i in range(5):
                new_value = 50.0 + (i + 1) * 10  # 60, 70, 80, 90, 100
                expected_total = new_value  # Should be the final value
                
                update_response = requests.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", 
                                             json={"value": new_value})
                if update_response.status_code != 200:
                    self.log_test("Event Guarantees", False, f"Failed to update risk (attempt {i+1})")
                    return False
                
                time.sleep(0.1)  # Small delay between updates
            
            # Wait for all events to process
            time.sleep(3)
            
            # Check final score
            response = requests.get(f"{SCORE_SERVICE_URL}/scores")
            if response.status_code != 200:
                self.log_test("Event Guarantees", False, "Failed to get final scores")
                return False
            
            scores = {s["category"]: s["total_value"] for s in response.json()}
            final_value = scores.get("guarantee_test", 0)
            
            # Should have the final value (at-least-once processing)
            correct_final_value = abs(final_value - expected_total) < 0.01
            
            self.log_test("At-Least-Once Delivery", correct_final_value,
                         f"Expected: {expected_total}, Final: {final_value}")
            
            # Check queue status for failed events
            queue_response = requests.get(f"{RISK_SERVICE_URL}/queue/status")
            if queue_response.status_code == 200:
                queue_status = queue_response.json()
                failed_events = queue_status.get("failed", 0)
                has_retry_mechanism = "retry" in str(queue_status).lower()
                
                self.log_test("Retry Mechanism", has_retry_mechanism,
                             f"Failed events: {failed_events}")
                
                return correct_final_value and has_retry_mechanism
            else:
                return correct_final_value
                
        except Exception as e:
            self.log_test("Event Guarantees", False, f"Error: {e}")
            return False

    def test_extensibility(self):
        """Test code structure for additional event types"""
        print("🔧 Testing Extensibility for Additional Event Types")
        print("=" * 50)
        
        try:
            # Test that we can handle different event types
            event_types = ["RiskCreated", "RiskUpdated", "RiskDeleted"]
            
            # Create a risk (RiskCreated)
            create_data = {
                "name": "extensibility_test",
                "value": 75.0,
                "category": "extensibility_test"
            }
            create_response = requests.post(f"{RISK_SERVICE_URL}/risks", json=create_data)
            
            # Update the risk (RiskUpdated)
            if create_response.status_code == 200:
                risk_id = create_response.json()["id"]
                update_response = requests.put(f"{RISK_SERVICE_URL}/risks/{risk_id}", 
                                             json={"value": 85.0})
                
                # Delete the risk (RiskDeleted)
                if update_response.status_code == 200:
                    delete_response = requests.delete(f"{RISK_SERVICE_URL}/risks/{risk_id}")
                    
                    # Wait for all events to process
                    time.sleep(2)
                    
                    # Check that all event types were processed
                    queue_response = requests.get(f"{RISK_SERVICE_URL}/queue/status")
                    if queue_response.status_code == 200:
                        queue_status = queue_response.json()
                        total_events = queue_status.get("total_events", 0)
                        completed_events = queue_status.get("completed", 0)
                        
                        # Should have at least 3 events (create, update, delete)
                        has_multiple_events = total_events >= 3
                        events_processed = completed_events >= 3
                        
                        self.log_test("Multiple Event Types", has_multiple_events,
                                     f"Total events: {total_events}")
                        
                        self.log_test("Event Processing", events_processed,
                                     f"Completed events: {completed_events}")
                        
                        return has_multiple_events and events_processed
                    else:
                        self.log_test("Event Type Extensibility", False, "Failed to get queue status")
                        return False
                else:
                    self.log_test("Event Type Extensibility", False, "Failed to update risk")
                    return False
            else:
                self.log_test("Event Type Extensibility", False, "Failed to create risk")
                return False
                
        except Exception as e:
            self.log_test("Event Type Extensibility", False, f"Error: {e}")
            return False

    def run_all_tests(self):
        """Run all Problem Definition compliance tests"""
        print("🧪 Problem Definition Compliance Test Suite")
        print("=" * 60)
        print("Testing against requirements and considerations from ProblemDefinition.md")
        print()
        
        # Run all tests
        tests = [
            ("Service Health", self.test_health_checks),
            ("Risk Entity Creation", self.test_risk_entity_creation),
            ("RiskScore Aggregation", self.test_risk_score_aggregation),
            ("Event-Driven Updates", self.test_event_driven_updates),
            ("Event-Driven Architecture", self.test_event_driven_architecture),
            ("Persistent Storage", self.test_persistent_storage),
            ("Eventual Consistency", self.test_eventual_consistency),
            ("Event Processing Guarantees", self.test_event_guarantees),
            ("Extensibility", self.test_extensibility)
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            try:
                result = test_func()
                if result:
                    passed_tests += 1
            except Exception as e:
                print(f"❌ {test_name} - Exception: {e}")
                print()
        
        # Summary
        print("📊 Test Summary")
        print("=" * 60)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        print()
        
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! Problem Definition fully satisfied!")
        else:
            print("⚠️  Some tests failed. Review the results above.")
        
        return passed_tests == total_tests

if __name__ == "__main__":
    print("🚀 Starting Problem Definition Compliance Testing")
    print("Make sure both services are running:")
    print("  - Risk Service: python risk_service.py")
    print("  - Score Service: python score_service.py")
    print()
    
    tester = ProblemDefinitionTester()
    
    try:
        success = tester.run_all_tests()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Testing interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n❌ Testing failed with error: {e}")
        exit(1)
