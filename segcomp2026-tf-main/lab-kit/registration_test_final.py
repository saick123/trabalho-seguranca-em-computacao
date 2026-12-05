import requests
import json
import os
from datetime import datetime

# Configuration
TARGET_URL = "http://127.0.0.1:3000"
REPORT_FILE = "/home/msmartin/saick/trabalho-seguranca-em-computacao/segcomp2026-tf-main/lab-kit/vulnerability_findings.md"

def test_registration_endpoint(endpoint, payload, description):
    """Test registration endpoint with given payload"""
    url = f"{TARGET_URL}{endpoint}"
    
    try:
        # Try with JSON first
        response = requests.post(
            url,
            json=payload,
            headers={
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            timeout=5
        )
        
        return {
            'status_code': response.status_code,
            'content_type': response.headers.get('Content-Type', 'unknown'),
            'body': response.text[:500] if len(response.text) > 500 else response.text,
            'json_body': response.json() if response.content and response.headers.get('Content-Type', '').startswith('application/json') else None
        }
    except Exception as e:
        return {'error': str(e)}

def test_form_data_registration(endpoint, payload, description):
    """Test registration endpoint with form data"""
    url = f"{TARGET_URL}{endpoint}"
    
    try:
        response = requests.post(
            url,
            data=payload,
            headers={
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            timeout=5
        )
        
        return {
            'status_code': response.status_code,
            'content_type': response.headers.get('Content-Type', 'unknown'),
            'body': response.text[:500] if len(response.text) > 500 else response.text,
            'json_body': None
        }
    except Exception as e:
        return {'error': str(e)}

# Test endpoints to check
ENDPOINTS = [
    "/api/auth/register",
    "/api/register",
    "/register"
]

# Test payloads for input validation issues
TEST_PAYLOADS = [
    ({"email": "", "password": ""}, "Empty email and password (JSON)"),
    ({"email": "   ", "password": "   "}, "Whitespace only email and password (JSON)"),
    ({"email": None, "password": None}, "Null email and password (JSON)"),
    ({"username": "", "password": ""}, "Empty username and password (JSON)"),
    ({"username": "test", "password": ""}, "Valid username, empty password (JSON)"),
    ({"email": "test@test.com", "password": "", "firstName": "", "lastName": ""}, "Email valid, others empty (JSON)"),
]

results = []
vulnerabilities = []

print("="*60)
print("OWASP JUICE SHOP - REGISTRATION INPUT VALIDATION TEST")
print("="*60)
print(f"Timestamp: {datetime.now().isoformat()}")
print(f"Target: {TARGET_URL}")
print()

# Test all endpoints with all payloads
for endpoint in ENDPOINTS:
    for payload, description in TEST_PAYLOADS:
        print(f"Testing: {endpoint} - {description}")
        result = test_registration_endpoint(endpoint, payload, description)
        
        if 'error' not in result:
            results.append({
                'endpoint': endpoint,
                'payload': payload,
                'description': description,
                'result': result
            })
            
            print(f"  Status: {result['status_code']}")
            print(f"  Content-Type: {result['content_type']}")
            print(f"  Body Preview: {result['body'][:200]}")
            
            # Check for vulnerabilities
            if result['status_code'] in [200, 201]:
                vulnerabilities.append({
                    'type': 'Input Validation Bypass',
                    'endpoint': endpoint,
                    'description': description,
                    'status_code': result['status_code'],
                    'details': f"Server accepted {payload}"
                })
            elif "error" in str(result.get('json_body', {})).lower():
                # Check if error message reveals info
                json_body = result.get('json_body')
                if json_body and 'error' in str(json_body).lower():
                    print(f"  Error Message: {json_body}")
            
            print()

print("="*60)
print("SUMMARY")
print("="*60)
print(f"Total tests: {len(results)}")
print(f"Potential vulnerabilities found: {len(vulnerabilities)}")

if vulnerabilities:
    print("\nVULNERABILITIES DETECTED:")
    for v in vulnerabilities:
        print(f"  - {v['type']}: {v['description']} @ {v['endpoint']}")
else:
    print("No clear input validation bypass detected")

# Check if we need to test with form data instead
print("\nTesting with form-data encoding...")
form_payloads = [
    ({"email": "", "password": ""}, "Empty fields (form)"),
    ({"username": "test", "password": "", "confirmPassword": ""}, "Empty password fields (form)"),
]

for payload, description in form_payloads:
    result = test_form_data_registration("/api/auth/register", payload, description)
    print(f"{description}: Status {result.get('status_code', 'ERROR')}")

print("\nTest complete!")
