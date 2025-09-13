#!/usr/bin/env python3
"""
Final verification of ProblemDefinition.md requirements
"""

import requests
import time

def main():
    print('🎯 FINAL ProblemDefinition.md VERIFICATION')
    print('=' * 60)

    tests_passed = 0
    total_tests = 0

    # 1. Service Health
    total_tests += 1
    try:
        r1 = requests.get('http://localhost:8000/')
        r2 = requests.get('http://localhost:8001/')
        if r1.status_code == 200 and r2.status_code == 200:
            print('✅ 1. Services Health: PASS')
            tests_passed += 1
        else:
            print('❌ 1. Services Health: FAIL')
    except:
        print('❌ 1. Services Health: FAIL')

    # 2. Risk Entity Creation
    total_tests += 1
    try:
        risk_data = {'name': 'Final Test Risk', 'value': 200.0, 'category': 'final_test'}
        response = requests.post('http://localhost:8000/risks', json=risk_data)
        if response.status_code == 200:
            risk = response.json()
            print(f'✅ 2. Risk Creation: PASS (ID={risk["id"]})')
            tests_passed += 1
            risk_id = risk['id']
        else:
            print('❌ 2. Risk Creation: FAIL')
            risk_id = None
    except:
        print('❌ 2. Risk Creation: FAIL')
        risk_id = None

    # 3. RiskScore Calculation
    total_tests += 1
    try:
        time.sleep(2)
        response = requests.get('http://localhost:8001/scores')
        if response.status_code == 200:
            scores = response.json()
            test_score = next((s for s in scores if s['category'] == 'final_test'), None)
            if test_score and test_score['total_value'] == 200.0:
                print('✅ 3. RiskScore Calculation: PASS')
                tests_passed += 1
            else:
                print('❌ 3. RiskScore Calculation: FAIL')
        else:
            print('❌ 3. RiskScore Calculation: FAIL')
    except:
        print('❌ 3. RiskScore Calculation: FAIL')

    # 4. Risk Update and Recalculation
    total_tests += 1
    try:
        if risk_id:
            update_data = {'value': 300.0}
            response = requests.put(f'http://localhost:8000/risks/{risk_id}', json=update_data)
            if response.status_code == 200:
                time.sleep(2)
                response = requests.get('http://localhost:8001/scores')
                if response.status_code == 200:
                    scores = response.json()
                    test_score = next((s for s in scores if s['category'] == 'final_test'), None)
                    if test_score and test_score['total_value'] == 300.0:
                        print('✅ 4. Risk Update & Recalculation: PASS')
                        tests_passed += 1
                    else:
                        print('❌ 4. Risk Update & Recalculation: FAIL')
                else:
                    print('❌ 4. Risk Update & Recalculation: FAIL')
            else:
                print('❌ 4. Risk Update & Recalculation: FAIL')
        else:
            print('❌ 4. Risk Update & Recalculation: FAIL (no risk ID)')
    except:
        print('❌ 4. Risk Update & Recalculation: FAIL')

    # 5. Event Queue Status
    total_tests += 1
    try:
        response = requests.get('http://localhost:8000/queue/status')
        if response.status_code == 200:
            print('✅ 5. Event Queue Status: PASS')
            tests_passed += 1
        else:
            print('❌ 5. Event Queue Status: FAIL')
    except:
        print('❌ 5. Event Queue Status: FAIL')

    print('\n' + '=' * 60)
    print(f'📊 RESULTS: {tests_passed}/{total_tests} tests passed')
    
    if tests_passed == total_tests:
        print('🎉 ALL TESTS PASSED!')
        print('✅ System fully meets ProblemDefinition.md requirements!')
        return True
    else:
        print('⚠️  Some tests failed.')
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
