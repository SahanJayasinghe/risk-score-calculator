#!/usr/bin/env python3
"""
Verify ProblemDefinition.md requirements
"""

import requests
import time

def main():
    print('🔍 ProblemDefinition.md Verification')
    print('=' * 50)

    # Test 1: Create Risk
    print('1. Creating Risk...')
    risk_data = {'name': 'Test Risk', 'value': 100.0, 'category': 'test'}
    response = requests.post('http://localhost:8000/risks', json=risk_data)
    if response.status_code == 200:
        risk = response.json()
        print(f'   ✅ Created Risk: ID={risk["id"]}, Value={risk["value"]}')
        risk_id = risk['id']
    else:
        print(f'   ❌ Failed: {response.status_code}')
        return False

    # Test 2: Check RiskScore
    print('2. Checking RiskScore...')
    time.sleep(2)
    response = requests.get('http://localhost:8001/scores')
    if response.status_code == 200:
        scores = response.json()
        test_score = next((s for s in scores if s['category'] == 'test'), None)
        if test_score:
            print(f'   ✅ RiskScore: {test_score["total_value"]}')
        else:
            print('   ❌ No score found')
            return False
    else:
        print(f'   ❌ Failed: {response.status_code}')
        return False

    # Test 3: Update Risk
    print('3. Updating Risk...')
    update_data = {'value': 150.0}
    response = requests.put(f'http://localhost:8000/risks/{risk_id}', json=update_data)
    if response.status_code == 200:
        print('   ✅ Risk updated')
    else:
        print(f'   ❌ Update failed: {response.status_code}')
        return False

    # Test 4: Check Updated RiskScore
    print('4. Checking Updated RiskScore...')
    time.sleep(2)
    response = requests.get('http://localhost:8001/scores')
    if response.status_code == 200:
        scores = response.json()
        test_score = next((s for s in scores if s['category'] == 'test'), None)
        if test_score and test_score['total_value'] == 150.0:
            print(f'   ✅ RiskScore updated: {test_score["total_value"]}')
        else:
            print(f'   ❌ RiskScore not updated: {test_score["total_value"] if test_score else "Not found"}')
            return False
    else:
        print(f'   ❌ Failed: {response.status_code}')
        return False

    print('\n🎉 ALL TESTS PASSED!')
    print('✅ System meets ProblemDefinition.md requirements!')
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
