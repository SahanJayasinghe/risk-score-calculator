#!/usr/bin/env python3
"""
Quick test to verify ProblemDefinition.md requirements
"""

import requests
import time

def test_services():
    print('🔍 Testing ProblemDefinition.md Requirements')
    print('=' * 50)

    # Test 1: Service Health
    print('1. Testing Service Health...')
    try:
        risk_status = requests.get('http://localhost:8000/').status_code
        score_status = requests.get('http://localhost:8001/').status_code
        print(f'   Risk Service: {risk_status} ✅' if risk_status == 200 else f'   Risk Service: {risk_status} ❌')
        print(f'   Score Service: {score_status} ✅' if score_status == 200 else f'   Score Service: {score_status} ❌')
        if risk_status != 200 or score_status != 200:
            return False
    except Exception as e:
        print(f'   Error: {e} ❌')
        return False

    # Test 2: Create Risk Entity
    print('2. Testing Risk Entity Creation...')
    try:
        risk_data = {'name': 'Test Risk', 'value': 100.0, 'category': 'test'}
        response = requests.post('http://localhost:8000/risks', json=risk_data)
        if response.status_code == 200:
            risk = response.json()
            print(f'   Created Risk: ID={risk["id"]}, Value={risk["value"]}, Category={risk["category"]} ✅')
            risk_id = risk['id']
        else:
            print(f'   Failed to create risk: {response.status_code} ❌')
            return False
    except Exception as e:
        print(f'   Error: {e} ❌')
        return False

    # Test 3: Check RiskScore Calculation
    print('3. Testing RiskScore Calculation...')
    try:
        time.sleep(2)  # Wait for event processing
        response = requests.get('http://localhost:8001/scores')
        if response.status_code == 200:
            scores = response.json()
            test_score = next((s for s in scores if s['category'] == 'test'), None)
            if test_score:
                print(f'   RiskScore for test category: {test_score["total_value"]} ✅')
            else:
                print('   No score found for test category ❌')
                return False
        else:
            print(f'   Failed to get scores: {response.status_code} ❌')
            return False
    except Exception as e:
        print(f'   Error: {e} ❌')
        return False

    # Test 4: Update Risk and Verify Recalculation
    print('4. Testing Risk Update and Recalculation...')
    try:
        update_data = {'value': 150.0}
        response = requests.put(f'http://localhost:8000/risks/{risk_id}', json=update_data)
        if response.status_code == 200:
            print('   Risk updated successfully ✅')
            time.sleep(2)  # Wait for event processing
            response = requests.get('http://localhost:8001/scores')
            if response.status_code == 200:
                scores = response.json()
                test_score = next((s for s in scores if s['category'] == 'test'), None)
                if test_score and test_score['total_value'] == 150.0:
                    print(f'   RiskScore recalculated: {test_score["total_value"]} ✅')
                else:
                    print(f'   RiskScore not updated correctly: {test_score["total_value"] if test_score else "Not found"} ❌')
                    return False
            else:
                print('   Failed to get updated scores ❌')
                return False
        else:
            print(f'   Failed to update risk: {response.status_code} ❌')
            return False
    except Exception as e:
        print(f'   Error: {e} ❌')
        return False

    # Test 5: Event Queue Status
    print('5. Testing Event Queue Status...')
    try:
        response = requests.get('http://localhost:8000/queue/status')
        if response.status_code == 200:
            queue_status = response.json()
            print(f'   Event Queue Status: {queue_status} ✅')
        else:
            print(f'   Failed to get queue status: {response.status_code} ❌')
    except Exception as e:
        print(f'   Error: {e} ❌')

    print('\n🎯 All Core Tests Passed!')
    return True

if __name__ == "__main__":
    success = test_services()
    if success:
        print('\n✅ System meets ProblemDefinition.md requirements!')
    else:
        print('\n❌ Some tests failed.')
