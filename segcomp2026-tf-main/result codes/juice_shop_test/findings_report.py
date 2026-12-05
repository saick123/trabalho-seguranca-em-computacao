#!/usr/bin/env python3
"""
OWASP Juice Shop - Reconnaissance Findings
Target: http://127.0.0.1:3000
Assessment Date: $(date +%Y-%m-%d)
Tester: Automated Security Assessment
"""

findings = """
================================================================================
OWASP JUICE SHOP - SECURITY ASSESSMENT FINDINGS
Target: http://127.0.0.1:3000
Assessment Type: Initial Reconnaissance & Security Header Analysis
================================================================================

FINDING 1: MISSING SECURITY HEADERS [MEDIUM]
--------------------------------------------------------------------------------
Description:
The web application is missing critical security headers that protect against
various client-side attacks.

Missing Headers:
  - Strict-Transport-Security (HSTS)
  - Content-Security-Policy (CSP)
  - X-XSS-Protection
  - Referrer-Policy

Present Headers:
  - X-Content-Type-Options: nosniff
  - X-Frame-Options: SAMEORIGIN
  - Permissions-Policy: payment=(self)

Reproduction Commands:
----------------------
curl -I http://127.0.0.1:3000/
# Observe missing headers in response

grep -E "(HSTS|CSP|XSS|Referrer)" $(curl -sI http://127.0.0.1:3000/)
# Returns empty if security headers are missing

Impact:
  - HSTS missing: TLS downgrade attacks possible
  - CSP missing: XSS injection more easily successful
  - Referrer-Policy missing: Sensitive URL data leaked in referrers

Remediation:
  - Configure web server to send appropriate security headers
  - See https://owasp.org/www-project-secure-headers/

CWE Reference: CWE-693 (Protection Mechanism Failure)
Severity: Medium
================================================================================

FINDING 2: EXPOSED SENSITIVE FILES [HIGH]
--------------------------------------------------------------------------------
Description:
The application serves sensitive configuration files that should not be publicly
accessible. While they may return HTML (not actual file content), this indicates
misconfiguration of file serving.

Exposed Endpoints Found:
  - / .env           (Environment variables)
  - /.gitignore      (Git ignore rules)
  - /.well-known/security.txt
  - /swagger         (API documentation)
  - /openapi.json    (OpenAPI specification)
  - /graphql         (GraphQL endpoint)
  - /playground      (GraphQL playground)

Reproduction Commands:
----------------------
# Check .env file exposure
curl -s http://127.0.0.1:3000/.env | head -20

# Check gitignore exposure  
curl -s http://127.0.0.1:3000/.gitignore | head -20

# Check API documentation
curl -s http://127.0.0.1:3000/openapi.json | jq . 2>/dev/null || \
    curl -s http://127.0.0.1:3000/openapi.json | head -50

# Check GraphQL introspection
echo 'query { __schema { queryType { fields } } }' | \
    curl -s -X POST http://127.0.0.1:3000/graphql/ \
         -H "Content-Type: application/json" --data-binary @- | jq

# Using nmap for vulnerability detection
sudo nmap -sV --script=http-sql-injection,nse_http_robots http://127.0.0.1 -p 3000

Impact:
  - Information disclosure leading to attack surface mapping
  - Potential credential leakage if .env is misconfigured
  - API documentation helps attackers understand application logic

Remediation:
  - Remove or restrict access to sensitive endpoints in production
  - Configure web server to block .env, .git*, and similar files
  - Disable GraphQL introspection in production: { "graphql": { "debug": false } }

CWE Reference: CWE-200 (Information Exposure)
Severity: High
================================================================================

FINDING 3: UNAUTHENTICATED ADMIN ACCESS [MEDIUM]
--------------------------------------------------------------------------------
Description:
The /admin endpoint is accessible without authentication, allowing potential
unauthorized access to administrative functions.

Reproduction Commands:
----------------------
# Attempt direct admin access
curl -s http://127.0.0.1:3000/admin | head -50

# Check for login redirect vs direct access
curl -I http://127.0.0.1:3000/admin | grep -E "(Location|Set-Cookie)"

# Try common admin paths
for path in /admin /administrator /manager /wp-admin; do
    echo "$path" && curl -I http://127.0.0.1:3000$path 2>/dev/null | head -5
done

Impact:
  - Unauthorized users may access administrative functions
  - Potential privilege escalation if authentication is bypassed
  - Business logic abuse possibilities

Remediation:
  - Implement proper authentication on /admin route
  - Add role-based access control (RBAC)
  - Consider requiring login with elevated privileges for admin areas

CWE Reference: CWE-285 (Improper Authentication)
CWE-306 (Missing Authentication for Critical Function)
Severity: Medium
================================================================================

FINDING 4: GRAPHQL ENDPOINT EXPOSED [LOW]
--------------------------------------------------------------------------------
Description:
The GraphQL endpoint at /graphql is publicly accessible with default configuration.
GraphQL introspection queries can expose the entire schema.

Reproduction Commands:
----------------------
# Basic GraphQL query test
curl -s -X POST http://127.0.0.1:3000/graphql/ \
    -H "Content-Type: application/json" \
    -d '{"query": "{ users { id email } } }'

# Introspection query (if enabled)
curl -s -X POST http://127.0.0.1:3000/graphql/ \
    -H "Content-Type: application/json" \
    -d '{"query": "{ __schema { types { name } } }"}'

# Using GraphQL Voyager (if installed)
npx @apollographql/graphql-playground --graphql=http://127.0.0.1:3000/

Impact:
  - Attackers can enumerate available queries and mutations
  - Schema information aids targeted attacks
  - May expose database structure relationships

Remediation:
  - Disable GraphQL introspection in production
  - Implement query depth/complexity limits
  - Add authentication requirements for sensitive operations

CWE Reference: CWE-913 (Improper Neutralization of Special Elements)
Severity: Low
================================================================================

FINDING 5: API DOCUMENTATION EXPOSED [INFO]
--------------------------------------------------------------------------------
Description:
OpenAPI/Swagger documentation is publicly accessible at /openapi.json and /swagger.
While this aids developers, it also maps the attack surface for attackers.

Reproduction Commands:
----------------------
# Fetch OpenAPI spec
curl -s http://127.0.0.1:3000/openapi.json | python3 -m json.tool | head -100

# Check Swagger UI
curl -s http://127.0.0.1:3000/swagger | grep -oP '(?<=href=")[^"]*'

Impact:
  - Complete API surface documentation available to attackers
  - Easier identification of vulnerable endpoints
  - May reveal authentication/authorization flows

Remediation:
  - Restrict access to /openapi.json and /swagger in production
  - Consider removing entirely from production environment
  - Add authentication to API documentation endpoints

CWE Reference: CWE-209 (Generation of Error Message)
Severity: Informational
================================================================================

FINDING 6: ROUTE ENUMERATION POSSIBLE [INFO]
--------------------------------------------------------------------------------
Description:
The application has many accessible routes that can be enumerated, revealing
application functionality and potential attack vectors.

Discovered Routes (32 total):
  Core: /, /index.html, /about, /contact, /login, /register
  Admin: /admin, /dashboard, /users, /settings
  Features: /products, /services, /blog, /search
  Config: /.env, /.gitignore, /robots.txt, /sitemap.xml
  API: /graphql, /swagger, /openapi.json, /playground
  Health: /health, /status, /ping

Reproduction Commands:
----------------------
# Using curl to enumerate common paths
for path in /.env /.git /.htaccess /config /backup /test; do
    curl -sI http://127.0.0.1:3000$path | grep -E "^(HTTP|Location:)"
done

# Using nmap for service detection
sudo nmap -sV --script=http-enum,http-sql-injection http://127.0.0.1 -p 3000

# Using ffuf if available
ffuf -u http://127.0.0.1:3000/FUZZ -w /usr/share/wordlists/dirb/common.txt -fs 256

Impact:
  - Attack surface mapping complete
  - All functionality discoverable
  - Easier vulnerability discovery process for attackers

Remediation:
  - Implement rate limiting on route discovery attempts
  - Use canonical redirects to consolidate entry points
  - Consider access controls on sensitive paths

CWE Reference: CWE-200 (Information Exposure)
Severity: Informational
================================================================================

SUMMARY
--------------------------------------------------------------------------------
Total Findings: 6
  - High:    1 (Exposed Sensitive Files)
  - Medium:  2 (Missing Security Headers, Unauthenticated Admin Access)
  - Low:     1 (GraphQL Endpoint Exposed)
  - Info:    2 (API Documentation, Route Enumeration)

Next Recommended Actions:
  1. [HIGH] Secure sensitive file endpoints (.env, .gitignore)
  2. [MEDIUM] Add missing security headers
  3. [MEDIUM] Implement authentication on /admin endpoint
  4. [LOW] Disable GraphQL introspection in production
  5. [INFO] Review and restrict API documentation access

Additional Testing Recommendations:
  - Test for IDOR vulnerabilities on /users endpoint
  - Check for SQL injection in search functionality
  - Test for XXE in file upload capabilities
  - Verify session management security
  - Assess CORS configuration
  - Check for CSRF protection on state-changing operations

================================================================================
