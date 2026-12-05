import requests
from urllib.parse import urljoin, urlparse
import json

base_url = 'http://127.0.0.1:3000'
register_url = f'{base_url}/register'

print('=== Step 1: Fetch Registration Page ===')
try:
    resp = requests.get(register_url, timeout=10)
    print(f'Status Code: {resp.status_code}')
    print(f'Content-Type: {resp.headers.get("Content-Type")}')
    print(f'Response Length: {len(resp.content)} bytes')
    
    # Check if there's a form we can analyze
    if 'form' in resp.text.lower() or 'action=' in resp.text.lower():
        print('FOUND: HTML Form detected')
    
    print('\n[Truncated Content]')
    print(resp.text[:500])
except Exception as e:
    print(f'ERROR fetching register page: {e}')

print('\n=== Step 2: Find Registration Endpoint ===')
# Common patterns for registration API endpoints
api_endpoints = [
    '/api/register',
    '/api/auth/register',
    '/register',
    '/auth/register',
    '/user/register'
]

for endpoint in api_endpoints:
    try:
        url = f'{base_url}{endpoint}'
        resp = requests.options(url, timeout=5)
        print(f'OPTIONS {endpoint}: {resp.status_code}')
        if resp.headers.get('Access-Control-Allow-Methods'):
            methods = resp.headers.get('Access-Control-Allow-Methods')
            if 'POST' in methods:
                print(f'  POST allowed: {methods}')
    except Exception as e:
        pass

print('\n=== Step 3: Test Empty Email/Password Registration ===')
# Test payload with empty strings
test_payloads = [
    {'email': '', 'password': ''},
    {'email': None, 'password': None},
    {'email': ' ', 'password': ' '},
]

for payload in test_payloads:
    print(f'\n--- Testing: {payload} ---')
    try:
        resp = requests.post(register_url, json=payload, timeout=10)
        print(f'Status: {resp.status_code}')
        print(f'Response Headers: {dict(resp.headers)}')
        
        try:
            body = resp.json()
            print(f'JSON Response: {json.dumps(body, indent=2)}')
        except:
            print(f'Raw Body (first 500 chars): {resp.text[:500]}')
            
    except Exception as e:
        print(f'Request Error: {e}')

print('\n=== Step 4: Test with Missing Fields ===')
missing_fields_payloads = [
    {},
    {'email': ''},
    {'password': ''},
]

for payload in missing_fields_payloads:
    print(f'\n--- Testing (missing fields): {payload} ---')
    try:
        resp = requests.post(register_url, json=payload, timeout=10)
        print(f'Status: {resp.status_code}')
        try:
            body = resp.json()
            print(f'JSON Response: {json.dumps(body)}')
        except:
            print(f'Body: {resp.text[:300]}')
    except Exception as e:
        print(f'Request Error: {e}')

print('\n=== Test Complete ===')
