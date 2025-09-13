#!/usr/bin/env python3
"""
Comprehensive test to verify ProblemDefinition.md requirements
"""

import requests
import time
import json
from typing import Dict, List, Any

class ProblemDefinitionTester:
    def __init__(self):
        self.risk_service_url = "http://localhost:8000"
        self.score_service_url = "http://localhost:8001"
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"    {details}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details
        })
        
    def check_services_health(self) -> bool:
        """Test 1: Verify both services are running"""
        print("\n🔍 TEST 1: Service Health Check")
        print("=" * 50)
        
        try:
            # Check Risk Service
            risk_response = requests.get(f"{self.risk_service_url}/", timeout=5)
            risk_healthy = risk_response.status_code == 200
            self.log_test("Risk Service Health", risk_healthy, 
                         f"Status: {risk_response.status_code}")
            
            # Check Score Service
            score_response = requests.get(f"{self.score_service_url}/", timeout=5)
            score_healthy = score_response.status_code == 200
            self.log_test("Score Service Health", score_healthy,
                         f"Status: {score_response.status_code}")
            
            return risk_healthy and score_healthy
            
        except Exception as e:
            self.log_test("Service Health Check", False, f"Error: {e}")
            return False
    
    def test_risk_entity_creation(self) -> bool:
        """Test 2: Risk entity creation with required fields"""
        print("\n🔍 TEST 2: Risk Entity Creation")
        print("=" * 50)
        
        try:
            # Test data
            test_risks = [
                {"name": "Credit Risk", "value": 100.0, "category": "financial"},
                {"name": "Operational Risk", "value": 75.5, "category": "operational"},
                {"name": "Market Risk", "value": 200.0, "category": "financial"},
                {"name": "Compliance Risk", "value": 50.0, "category": "regulatory"}
            ]
            
            created_risks = []
            
            for i, risk_data in enumerate(test_risks):
                response = requests.post(
                    f"{self.risk_service_url}/risks",
                    json=risk_data,
                    timeout=10
                )
                
                success = response.status_code == 200
                if success:
                    risk = response.json()
                    created_risks.append(risk)
                    self.log_test(f"Create Risk {i+1}: {risk_data['name']}", True,
                                f"ID: {risk['id']}, Value: {risk['value']}")
                else:
                    self.log_test(f"Create Risk {i+1}: {risk_data['name']}", False,
                                f"Status: {response.status_code}, Error: {response.text}")
            
            return len(created_risks) == len(test_risks)
            
        except Exception as e:
            self.log_test("Risk Entity Creation", False, f"Error: {e}")
            return False
    
    def test_risk_score_calculation(self) -> bool:
        """Test 3: RiskScore calculation as sum of Risk values by category"""
        print("\n🔍 TEST 3: RiskScore Calculation")
        print("=" * 50)
        
        try:
            # Wait for events to process
            time.sleep(2)
            
            # Get all risk scores
            response = requests.get(f"{self.score_service_url}/scores", timeout=10)
            success = response.status_code == 200
            
            if success:
                scores = response.json()
                self.log_test("Fetch Risk Scores", True, f"Found {len(scores)} categories")
                
                # Verify expected categories and values
                expected_scores = {
                    "financial": 300.0,  # 100 + 200
                    "operational": 75.5,
                    "regulatory": 50.0
                }
                
                for score in scores:
                    category = score['category']
                    total_value = score['total_value']
                    expected = expected_scores.get(category, 0)
                    
                    score_correct = abs(total_value - expected) < 0.01
                    self.log_test(f"Score for {category}", score_correct,
                                f"Expected: {expected}, Got: {total_value}")
                
                return all(abs(score['total_value'] - expected_scores.get(score['category'], 0)) < 0.01 
                          for score in scores)
            else:
                self.log_test("Fetch Risk Scores", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("RiskScore Calculation", False, f"Error: {e}")
            return False
    
    def test_risk_updates_trigger_recalculation(self) -> bool:
        """Test 4: Risk updates trigger RiskScore recalculation"""
        print("\n🔍 TEST 4: Risk Updates Trigger Recalculation")
        print("=" * 50)
        
        try:
            # Get current scores
            response = requests.get(f"{self.score_service_url}/scores", timeout=10)
            if response.status_code != 200:
                self.log_test("Get Initial Scores", False, f"Status: {response.status_code}")
                return False
                
            initial_scores = {score['category']: score['total_value'] for score in response.json()}
            self.log_test("Get Initial Scores", True, f"Financial: {initial_scores.get('financial', 0)}")
            
            # Update a risk value
            update_data = {"value": 150.0}  # Change from 100 to 150
            response = requests.put(f"{self.risk_service_url}/risks/1", json=update_data, timeout=10)
            
            if response.status_code != 200:
                self.log_test("Update Risk", False, f"Status: {response.status_code}")
                return False
                
            self.log_test("Update Risk", True, "Changed value from 100 to 150")
            
            # Wait for event processing
            time.sleep(2)
            
            # Check updated scores
            response = requests.get(f"{self.score_service_url}/scores", timeout=10)
            if response.status_code != 200:
                self.log_test("Get Updated Scores", False, f"Status: {response.status_code}")
                return False
                
            updated_scores = {score['category']: score['total_value'] for score in response.json()}
            financial_updated = updated_scores.get('financial', 0)
            expected_financial = 350.0  # 150 + 200
            
            score_updated = abs(financial_updated - expected_financial) < 0.01
            self.log_test("Score Recalculation", score_updated,
                        f"Expected: {expected_financial}, Got: {financial_updated}")
            
            return score_updated
            
        except Exception as e:
            self.log_test("Risk Updates Trigger Recalculation", False, f"Error: {e}")
            return False
    
    def test_risk_deletion_updates_scores(self) -> bool:
        """Test 5: Risk deletion updates RiskScore"""
        print("\n🔍 TEST 5: Risk Deletion Updates Scores")
        print("=" * 50)
        
        try:
            # Get current scores
            response = requests.get(f"{self.score_service_url}/scores", timeout=10)
            if response.status_code != 200:
                self.log_test("Get Scores Before Deletion", False, f"Status: {response.status_code}")
                return False
                
            initial_scores = {score['category']: score['total_value'] for score in response.json()}
            self.log_test("Get Scores Before Deletion", True, f"Financial: {initial_scores.get('financial', 0)}")
            
            # Delete a risk
            response = requests.delete(f"{self.risk_service_url}/risks/2", timeout=10)  # Delete market risk
            if response.status_code != 200:
                self.log_test("Delete Risk", False, f"Status: {response.status_code}")
                return False
                
            self.log_test("Delete Risk", True, "Deleted market risk (value: 200)")
            
            # Wait for event processing
            time.sleep(2)
            
            # Check updated scores
            response = requests.get(f"{self.score_service_url}/scores", timeout=10)
            if response.status_code != 200:
                self.log_test("Get Scores After Deletion", False, f"Status: {response.status_code}")
                return False
                
            updated_scores = {score['category']: score['total_value'] for score in response.json()}
            financial_updated = updated_scores.get('financial', 0)
            expected_financial = 150.0  # Only credit risk (150) remains
            
            score_updated = abs(financial_updated - expected_financial) < 0.01
            self.log_test("Score After Deletion", score_updated,
                        f"Expected: {expected_financial}, Got: {financial_updated}")
            
            return score_updated
            
        except Exception as e:
            self.log_test("Risk Deletion Updates Scores", False, f"Error: {e}")
            return False
    
    def test_event_driven_architecture(self) -> bool:
        """Test 6: Event-driven architecture verification"""
        print("\n🔍 TEST 6: Event-Driven Architecture")
        print("=" * 50)
        
        try:
            # Check event queue status
            response = requests.get(f"{self.risk_service_url}/queue/status", timeout=10)
            if response.status_code == 200:
                queue_status = response.json()
                self.log_test("Event Queue Status", True, f"Status: {queue_status}")
                
                # Verify queue has processed events
                total_events = queue_status.get('total_events_processed', 0)
                has_events = total_events > 0
                self.log_test("Events Processed", has_events, f"Total: {total_events}")
                
                return has_events
            else:
                self.log_test("Event Queue Status", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Event-Driven Architecture", False, f"Error: {e}")
            return False
    
    def test_consistency_guarantees(self) -> bool:
        """Test 7: Verify eventual consistency"""
        print("\n🔍 TEST 7: Eventual Consistency")
        print("=" * 50)
        
        try:
            # Create multiple risks rapidly
            rapid_risks = [
                {"name": f"Rapid Risk {i}", "value": 10.0 + i, "category": "test"}
                for i in range(5)
            ]
            
            # Create risks rapidly
            for risk_data in rapid_risks:
                requests.post(f"{self.risk_service_url}/risks", json=risk_data, timeout=5)
            
            self.log_test("Rapid Risk Creation", True, "Created 5 risks rapidly")
            
            # Wait for processing
            time.sleep(3)
            
            # Check final consistency
            response = requests.get(f"{self.score_service_url}/scores", timeout=10)
            if response.status_code == 200:
                scores = response.json()
                test_score = next((s for s in scores if s['category'] == 'test'), None)
                
                if test_score:
                    expected_total = sum(10.0 + i for i in range(5))  # 10+11+12+13+14 = 60
                    actual_total = test_score['total_value']
                    consistent = abs(actual_total - expected_total) < 0.01
                    
                    self.log_test("Eventual Consistency", consistent,
                                f"Expected: {expected_total}, Got: {actual_total}")
                    return consistent
                else:
                    self.log_test("Eventual Consistency", False, "Test category not found")
                    return False
            else:
                self.log_test("Eventual Consistency", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Eventual Consistency", False, f"Error: {e}")
            return False
    
    def run_all_tests(self) -> bool:
        """Run all tests and return overall success"""
        print("🚀 PROBLEM DEFINITION VERIFICATION TEST")
        print("=" * 60)
        print("Testing against ProblemDefinition.md requirements...")
        
        tests = [
            self.check_services_health,
            self.test_risk_entity_creation,
            self.test_risk_score_calculation,
            self.test_risk_updates_trigger_recalculation,
            self.test_risk_deletion_updates_scores,
            self.test_event_driven_architecture,
            self.test_consistency_guarantees
        ]
        
        results = []
        for test in tests:
            try:
                result = test()
                results.append(result)
            except Exception as e:
                print(f"❌ Test failed with exception: {e}")
                results.append(False)
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(results)
        total = len(results)
        
        for i, (test, result) in enumerate(zip(tests, results)):
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} Test {i+1}: {test.__name__}")
        
        print(f"\nOverall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 ALL TESTS PASSED! System meets ProblemDefinition.md requirements!")
        else:
            print("⚠️  Some tests failed. Check the details above.")
        
        return passed == total

if __name__ == "__main__":
    tester = ProblemDefinitionTester()
    success = tester.run_all_tests()
    exit(0 if success else 1)
