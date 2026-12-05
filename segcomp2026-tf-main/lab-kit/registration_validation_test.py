#!/usr/bin/env python3
"""
OWASP Juice Shop - Registration Input Validation Test
Tests for missing server-side validation on registration endpoint
"""

import requests
import json
import sys

TARGET = "http://127.0.0.1:3000"
ENDPOINTS_TO_TEST = [
    "/api/register",
    "/api/auth/register",
    "/register"
]

def test_endpoint(endpoint, data, headers=None):
    url = f"{TARGET}{endpoint}"
    try:
        response = requests.post(url, json=data if isinstance(data, dict) else data, 
                                headers=headers or {"Content-Type": "application/json"},
                                timeout=10)
        return {
            "status": response.status_code,
            "content_type": response.headers.get("Content-Type", "unknown"),
            "body_preview": response.text[:500] if len(response.text) > 500 else response.text,
            "json_body": response.json() if response.content and response.json is not None else None
        }
    except requests.RequestException as e:
        return {"error": str(e), "status": 0}

def main():
    print("="*60)
    print("OWASP JUICE SHOP - REGISTRATION INPUT VALIDATION TEST")
    print("="*60)
    
    vulnerabilities = []
    proper_rejections = 0
    total_tests = 0
    
    # Find working endpoint first
    print("\n[1] Discovering Registration API Endpoint...")
    working_endpoints = []
    for endpoint in ENDPOINTS_TO_TEST:
        result = test_endpoint(endpoint, {}, {"Content-Type": "application/json"})
        if result.get("status", 0) != 0 and "Unexpected path" not in str(result):
            print(f"  [+] {endpoint} - Status: {result.get('status')}")
            working_endpoints.append(endpoint)
    
    if not working_endpoints:
        print("  [-] No working API endpoint found, will test form endpoints")
        working_endpoints = ["/register"]
    
    # Test input validation with various invalid inputs
    test_cases = [
        {"name": "Empty email & password", "data": {"email": "", "password": ""}},
        {"name": "Whitespace email & password", "data": {"email": " ", "password": " "}},
        {"name": "Null values", "data": {"email": None, "password": None}},
        {"name": "Missing fields", "data": {}},
        {"name": "Empty username & password", "data": {"username": "", "password": ""}}
    ]
    
    print("\n[2] Testing Input Validation Bypass...")
    for endpoint in working_endpoints:
        for test_case in test_cases:
            total_tests += 1
            result = test_endpoint(endpoint, test_case["data"])
            status = result.get("status", 0)
            
            # Check if this is a vulnerability (200 OK with invalid data accepted)
            is_vuln = status == 200 and "text/html" in str(result.get("content_type", ""))
            
            if is_vuln:
                vulnerabilities.append({
                    "endpoint": endpoint,
                    "test_case": test_case["name"],
                    "status": status
                })
                print(f"  [!] VULNERABLE: {test_case['name']} @ {endpoint}")
                print(f"      Status: {status}")
            else:
                proper_rejections += 1
                print(f"  [OK] Rejected: {test_case['name']} @ {endpoint} (Status: {status})")
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Total tests: {total_tests}")
    print(f"Properly rejected: {proper_rejections}")
    print(f"Potential vulnerabilities: {len(vulnerabilities)}")
    
    if vulnerabilities:
        print("\nVULNERABILITIES DETECTED:")
        for vuln in vulnerabilities:
            print(f"  - Input Validation Bypass: {vuln['test_case']} @ {vuln['endpoint']}")
        return 1
    else:
        print("\n[OK] No input validation bypasses found")
        return 0

if __name__ == "__main__":
    sys.exit(main())

