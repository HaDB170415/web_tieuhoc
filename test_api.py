import urllib.request
import json
import subprocess
import time
import sys

import sys
sys.stdout.reconfigure(encoding='utf-8')

def test_endpoints():
    print("Testing database & API endpoints...")
    base = "http://localhost:8080/api"

    # 1. Test Courses Endpoint
    req = urllib.request.urlopen(f"{base}/courses?grade=1&subject=To%C3%A1n")
    res = json.loads(req.read().decode('utf-8'))
    assert res['success'] == True
    assert len(res['courses']) > 0
    print("[OK] Courses API Test passed:", len(res['courses']), "courses found.")

    # 2. Test 100+ Quiz Bank Endpoint
    req = urllib.request.urlopen(f"{base}/quiz/bank")
    res = json.loads(req.read().decode('utf-8'))
    assert res['success'] == True
    assert res['total_count'] >= 100
    print(f"[OK] Quiz Bank API Test passed: {res['total_count']} questions in question bank.")

    # 3. Test AI Assistant Chat Service
    post_data = json.dumps({"user_id": 1, "message": "5 + 3 bằng bao nhiêu hả cô?"}).encode('utf-8')
    req = urllib.request.Request(f"{base}/ai/ask", data=post_data, headers={'Content-Type': 'application/json'})
    res = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))
    assert res['success'] == True
    print("[OK] AI Assistant Chat Test passed:", res['reply'])

    # 4. Test Teacher Dashboard Stats
    req = urllib.request.urlopen(f"{base}/teacher/stats")
    res = json.loads(req.read().decode('utf-8'))
    assert res['success'] == True
    print("[OK] Teacher Dashboard Stats Test passed:", res['stats'])

    print("=== ALL API TESTS PASSED SUCCESSFULLY! ===")

if __name__ == '__main__':
    test_endpoints()
