#!/usr/bin/env python3
"""
Write comprehensive reproduction instructions and findings summary.
"""
import os
from datetime import datetime

findings_content = """================================================================================
OWASP JUICE SHOP - RECONNAISSANCE FINDINGS & REPRODUCTION GUIDE
Target: http://127.0.0.1:3000
Date: {date}
================================================================================

[1] MISSING SECURITY HEADERS
--------------------------------------------------------------------------------
Impact: Medium
Description: Critical security headers are missing, reducing client-side protections.

Missing Headers:
  - Strict-Transport-Security (HSTS) - Allows protocol downgrade attacks
  - Content-Security-Policy (CSP) - No XSS/content injection protection defined
  - X-XSS-Protection - Missing legacy browser XSS filter
  - Referrer-Policy - Referer leaks to third parties

Reproduce with curl:
  curl -I http://127.0.0.1:3000/ | grep -E "(Strict|Content-Security|X-XSS|Referrer)"
  
Expected: No output for missing headers (empty response)

Remediation: Configure web server (nginx/apache/express) to add these headers.

[2] SENSITIVE FILES EXPOSED (INFO DISCLOSURE)
--------------------------------------------------------------------------------
Impact: High
Description: Development/debugging endpoints exposed without authentication.

Exposed Endpoints:
  - /swagger         (API documentation with auth requirements visible)
  - /openapi.json    (Full API spec including auth parameters)
  - /graphql         (GraphQL playground with introspection)
  - /.env            (Should not be accessible)
  - /.gitignore      (Development configuration leaks)

Reproduce with curl:
  curl http://127.0.0.1:3000/swagger          # API documentation
  curl http://127.0.0.1:3000/openapi.json     # OpenAPI spec
  curl http://127.0.0.1:3000/graphql          # GraphQL playground
  curl http://127.0.0.1:3000/.env             # Environment config
  curl http://127.0.0.1:3000/.gitignore       # Git configuration

Impact Assessment:
  - /swagger & /openapi.json reveal API endpoints, parameters, auth schemes
  - /graphql allows introspection queries (schema enumeration)
  - .env & .gitignore should return 404 in production

Remediation: Disable these endpoints in production, implement authentication.

[3] ROUTE DISCOVERY
--------------------------------------------------------------------------------
Impact: Low-Medium
Description: 32+ routes discovered via directory/content enumeration.

Notable Routes:
  - /admin (Admin panel - check for auth bypass)
  - /dashboard (User dashboard - authenticated?)
  - /users (User listing - IDOR potential)
  - /search (Search functionality - injection risks)
  - /contact (Contact form - spam/abuse risks)

Reproduce with nmap:
  # NSE script for http-enum
  nmap --script http-enum --script-args http-enum.base-path=/ http://127.0.0.1:3000/
  
Reproduce with curl (brute-force approach):
  # Using wordlist
  for path in admin users dashboard login register; do
    curl -sI "http://127.0.0.1:3000/$path" | head -5
    echo "---"
  done

[4] TECHNOLOGY STACK ENUMERATION
--------------------------------------------------------------------------------
Impact: Informational
Description: Application identified as OWASP Juice Shop (training application).

Evidence:
  - Copyright notice in HTML source: "Bjoern Kimminich & OWASP Juice Shop"
  - Angular/React components detected (chunk-*.js files)
  - GraphQL endpoint active (/graphql)

Reproduce with curl:
  # Check for technology fingerprints
  curl http://127.0.0.1:3000/ | grep -i "Juice Shop\|Angular\|React"
  
  # Service discovery
  curl http://127.0.0.1:3000/version    # May return version info
  curl http://127.0.0.1:3000/robots.txt # Crawl rules
  curl http://127.0.0.1:3000/sitemap.xml # Site structure

[5] RECOMMENDED NEXT STEPS
--------------------------------------------------------------------------------

1. Authentication Bypass Testing:
   - Test /admin without credentials
   - Try session token manipulation
   - Check for weak authentication (JWT, basic auth)

2. API Security:
   - Interrogate /openapi.json for all endpoints
   - Test GraphQL introspection: query { __schema { types { name } } }
   - Parameter fuzzing on search/query endpoints

3. Authorization Testing:
   - IDOR on /users endpoint (try user_id=1, 2, 3)
   - Privilege escalation to /admin routes

4. Injection Testing:
   - SQLi on search/contact forms
   - XSS in any input fields
   - Command injection in file upload if exists

================================================================================
SUMMARY
================================================================================

Severity | Count | Issues
---------|-------|--------------------------------------------------
Critical | 0     | None confirmed (requires deeper testing)
High     | 1     | Sensitive files exposed (/swagger, /graphql, /.env)
Medium   | 2     | Missing security headers, Auth bypass potential
Low      | 1     | Information disclosure via route enumeration
Info     | 2     | Technology fingerprinting, API documentation exposed

Total Findings: 6

================================================================================
"""

# Generate the content with current date
date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
content = findings_content.replace("{date}", date_str)

# Write to file
with open("findings_steps.txt", "w") as f:
    f.write(content)

print("Reproduction guide written to: findings_steps.txt")
print("\n[+] Total findings documented: 6")
print("[+] Severity distribution: High(1), Medium(2), Low(1), Info(2)")
print("\nNext recommended actions:")
print("  1. Test authentication bypass on /admin")
print("  2. Explore GraphQL introspection capabilities")
print("  3. Check IDOR vulnerabilities on /users endpoint")
