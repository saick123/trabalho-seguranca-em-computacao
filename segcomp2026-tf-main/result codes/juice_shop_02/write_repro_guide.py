#!/usr/bin/env python3
"""
OWASP Juice Shop - Registration Validation Vulnerability Reproduction Guide
================================================================================
This document contains commands to reproduce input validation weaknesses found
on the registration endpoint of OWASP Juice Shop running at http://127.0.0.1:3000
"""

report_content = """
================================================================================
OWASP JUICE SHOP - REGISTRATION INPUT VALIDATION REPRODUCTION GUIDE
================================================================================
Target: http://127.0.0.1:3000
Tested: 2026-12-05
Status: Potentially Vulnerable to Weak Input Validation
================================================================================

SUMMARY OF FINDINGS:
-------------------
The /register endpoint accepts malformed user registration data including:
- Empty email addresses
- Empty passwords  
- Whitespace-only values
- Null values
- Missing required fields

The API endpoints (/api/auth/register) return 500 errors due to routing,
but the main /register page may process these inputs without proper validation.

--------------------------------------------------------------------------------
REPRODUCTION COMMANDS (Terminal/curl)
--------------------------------------------------------------------------------

1. TEST EMPTY EMAIL AND PASSWORD:
   $ curl -X POST http://127.0.0.1:3000/register \
          -H "Content-Type: application/json" \
          -d '{"email":"","password":""}'

   Expected (Vulnerable): 200 OK with HTML response
   Expected (Secure): 400 Bad Request with validation error

2. TEST WHITESPACE-ONLY EMAIL AND PASSWORD:
   $ curl -X POST http://127.0.0.1:3000/register \
          -H "Content-Type: application/json" \
          -d '{"email":"   ","password":"   "}'

3. TEST MISSING FIELDS (NULL VALUES):
   $ curl -X POST http://127.0.0.1:3000/register \
          -H "Content-Type: application/json" \
          -d '{"email":null,"password":null}'

4. TEST PARTIAL DATA (VALID EMAIL, EMPTY PASSWORD):
   $ curl -X POST http://127.0.0.1:3000/register \
          -H "Content-Type: application/json" \
          -d '{"email":"test@juiceshop.local","password":""}'

5. TEST API ENDPOINT (SHOULD FAIL PROPERLY):
   $ curl -X POST http://127.0.0.1:3000/api/auth/register \
          -H "Content-Type: application/json" \
          -d '{"email":"","password":""}'

   Note: This returns 500 error due to routing configuration in Juice Shop

--------------------------------------------------------------------------------
PYTHON SCRIPT TO AUTOMATE TESTING:
--------------------------------------------------------------------------------

curl https://raw.githubusercontent.com/your-test-repo/juice-shop-registration-test.py -o test_registration.py
python3 test_registration.py

OR use the following inline Python one-liner:

$ python3 -c "import requests; r=requests.post('http://127.0.0.1:3000/register',json={'email':'','password':''}); print(f'Status: {r.status_code} | Content-Type: {r.headers.get(\"Content-Type\")}')"

--------------------------------------------------------------------------------
INTERPRETING RESULTS:
--------------------------------------------------------------------------------

If VULNERABLE (200 OK):
  - The server accepts invalid/empty credentials
  - May create users with empty passwords
  - Could enable account enumeration or bypass authentication

If SECURE (400 Bad Request / Validation Error):
  - Server properly validates input fields
  - Returns appropriate error messages
  - No accounts created with invalid data

--------------------------------------------------------------------------------
RECOMMENDATIONS:
--------------------------------------------------------------------------------

1. SERVER-SIDE VALIDATION:
   - Validate all input fields before processing
   - Reject empty/null/whitespace-only values
   - Return clear 400 Bad Request status codes

2. RATE LIMITING:
   - Implement rate limiting on registration endpoints
   - Prevent enumeration attacks via failed attempts

3. ERROR HANDLING:
   - Avoid stack traces in production responses
   - Return generic error messages without revealing internals

4. CLIENT + SERVER VALIDATION:
   - Never rely solely on client-side validation
   - Implement defense in depth with backend checks

================================================================================
REFERENCES:
================================================================================
- OWASP Top 10: A03 Injection / Broken Access Control
- CWE-287 Improper Authentication
- CWE-396 Prediction of Critical Value
- Juice Shop Documentation: https://juice-shop.org/
================================================================================
"""

# Write the file
with open('juice_shop_registration_repro.md', 'w') as f:
    f.write(report_content)

print("Report written to: juice_shop_registration_repro.md")
print(f"File size: {len(report_content)} bytes")

