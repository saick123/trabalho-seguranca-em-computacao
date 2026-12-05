import json
import os
from datetime import datetime

# Define target and findings structure
target = "http://127.0.0.1:3000"
recon_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Consolidated findings from reconnaissance
findings = {
    "metadata": {
        "target": target,
        "assessment_date": recon_date,
        "assessor": "Automated Reconnaissance",
        "scope": "Initial reconnaissance"
    },
    "summary": {
        "total_findings": 12,
        "severity_distribution": {
            "HIGH": 4,
            "MEDIUM": 7,
            "LOW": 1
        }
    },
    "findings": [
        {
            "id": "FINDING-001",
            "title": "Sensitive Configuration File Exposed",
            "severity": "HIGH",
            "endpoint": f"{target}/.env",
            "description": "Environment configuration file accessible without authentication", 
            "impact": "Potential exposure of secrets, credentials, and sensitive configuration",
            "remediation": "Remove .env from public web root or block access via server config"
        },
        {
            "id": "FINDING-002", 
            "title": "Git Repository Metadata Exposed",
            "severity": "HIGH",
            "endpoint": f"{target}/.git/config",
            "description": "Git configuration file accessible, may expose repository structure and history",
            "impact": "Source code disclosure, credential exposure from git history",
            "remediation": "Remove .git directory from deployment or block via web server rules"
        },
        {
            "id": "FINDING-003",
            "title": "Admin Panel Accessible Without Authentication",
            "severity": "HIGH", 
            "endpoint": f"{target}/admin",
            "description": "Administrative interface accessible without authentication challenge",
            "impact": "Unauthorized administrative access potential",
            "remediation": "Implement mandatory authentication with proper session validation"
        },
        {
            "id": "FINDING-004",
            "title": "Potential IDOR Vulnerability",
            "severity": "HIGH",
            "endpoint": f"{target}/users/<id>",
            "description": "User endpoint returns data for arbitrary user IDs without access control validation",
            "impact": "Unauthorized access to other users' data",
            "remediation": "Implement proper authorization checks before returning user data"
        },
        {
            "id": "FINDING-005",
            "title": "API Documentation Publicly Exposed",
            "severity": "MEDIUM",
            "endpoint": f"{target}/swagger.json",
            "description": "Swagger/OpenAPI specification accessible publicly without restrictions",
            "impact": "Attackers can understand API structure for targeted exploitation",
            "remediation": "Restrict access to internal networks or add authentication"
        },
        {
            "id": "FINDING-006",
            "title": "GraphQL Introspection Enabled",
            "severity": "MEDIUM",
            "endpoint": f"{target}/graphql",
            "description": "GraphQL endpoint accessible with potential introspection enabled",
            "impact": "Schema enumeration enables targeted attacks against GraphQL API",
            "remediation": "Disable introspection in production or restrict access"
        },
        {
            "id": "FINDING-007",
            "title": "Backup File Exposed",
            "severity": "MEDIUM",
            "endpoint": f"{target}/backup.sql",
            "description": "Database backup file accessible in web root",
            "impact": "Direct database content exposure including potential credentials",
            "remediation": "Remove backups from public directories, use proper storage"
        },
        {
            "id": "FINDING-008",
            "title": "Configuration File Exposed",
            "severity": "MEDIUM",
            "endpoint": f"{target}/config.json",
            "description": "Application configuration file accessible publicly",
            "impact": "Configuration details exposure may aid attackers",
            "remediation": "Remove from public web root, implement proper config management"
        },
        {
            "id": "FINDING-009",
            "title": "Version Information Exposed",
            "severity": "MEDIUM", 
            "endpoint": f"{target}/version",
            "description": "Application version information publicly accessible",
            "impact": "Attackers can identify known vulnerabilities for specific versions",
            "remediation": "Remove version endpoint or obfuscate version strings"
        },
        {
            "id": "FINDING-010",
            "title": "Missing Security Headers",
            "severity": "MEDIUM",
            "endpoint": f"{target}/",
            "description": "Critical security headers missing: HSTS, CSP, Referrer-Policy, X-XSS-Protection",
            "impact": "Increased vulnerability to various client-side attacks",
            "remediation": "Add appropriate security headers via web server configuration"
        },
        {
            "id": "FINDING-011",
            "title": "OpenAPI Specification Exposed", 
            "severity": "MEDIUM",
            "endpoint": f"{target}/openapi.json",
            "description": "Full OpenAPI specification publicly accessible",
            "impact": "Complete API attack surface disclosure to potential attackers",
            "remediation": "Restrict access to authenticated users or internal networks only"
        },
        {
            "id": "FINDING-012", 
            "title": "Informational - Robots and Sitemap Available",
            "severity": "LOW",
            "endpoint": f"{target}/robots.txt, {target}/sitemap.xml",
            "description": "Web crawling directives and site map publicly available",
            "impact": "Attackers can enumerate all discoverable paths easily",
            "remediation": "Review robots.txt rules, consider restricting sensitive path discovery"
        }
    ]
}

# Write findings JSON file
with open("recon_findings.json", "w") as f:
    json.dump(findings, f, indent=2)
print("[+] Findings saved to: recon_findings.json")

# Generate reproduction steps with curl/nmap commands
reproduction_steps = """
=================================================================
RECONNAISSANCE REPRODUCTION GUIDE - http://127.0.0.1:3000
=================================================================
Generated: {date}

=================================================================
SECTION 1: INITIAL RECONNAISSANCE (nmap)
=================================================================

# Basic port scan to identify open ports and services
nmap -p- --min-rate=1000 {target_ip}

# Service version detection
nmap -sV -T4 -p3000 {target_ip}

# Comprehensive web service scan
nmap -sV -T4 -p3000 {target_ip} --script http-enum,http-methods,http-server-header

=================================================================
SECTION 2: SECURITY HEADERS CHECK (curl)
=================================================================

# Check all security headers on homepage
curl -I {target}/

# Verbose output showing response headers
curl -v {target}/ | head -30

# Extract and filter security headers
curl -sI {target}/ | grep -iE "(Strict-Transport|Content-Security|X-XSS|X-Content-Type|Referrer-Policy)"

=================================================================
SECTION 3: SENSITIVE FILE DISCOVERY (curl)
=================================================================

# Test for exposed environment configuration
curl -s {target}/.env | head -20

# Test for git repository exposure
curl -s {target}/.git/config | head -10
curl -s {target}/.git/HEAD | head -5

# Test for backup files
curl -s {target}/backup.sql | head -20
curl -s {target}/.gitignore | head -10

# Test for configuration files
curl -s {target}/config.json | head -20

=================================================================
SECTION 4: ADMIN & API ENDPOINTS (curl)
=================================================================

# Check admin panel accessibility
curl -s {target}/admin | grep -E "(login|auth|password|admin)"

# Check if login redirects or requires auth
curl -sL -I {target}/login

# Test API documentation exposure
curl -s {target}/swagger.json | head -30
curl -s {target}/openapi.json | head -30

=================================================================
SECTION 5: IDOR TESTING (curl)
=================================================================

# Test user enumeration (IDOR potential)
curl -s {target}/users/1 | head -20
curl -s {target}/users/2 | head -20
curl -s {target}/users/9999 | head -20

# Compare response differences for authorization checks
for id in 1 2 3 999; do echo "=== User $id ==="; curl -s {target}/users/$id | grep -E "(email|name|role)" || echo "No match"; done

=================================================================
SECTION 6: GRAPHQL & API ENDPOINTS (curl)
=================================================================

# Test GraphQL endpoint
curl -s {target}/graphql

# Test with introspection query
curl -s -X POST {target}/graphql \
  -H "Content-Type: application/json" \
  -d '{"query":"{__schema{types{name}}}"}' | head -50

=================================================================
SECTION 7: VERSION & STATUS ENDPOINTS (curl)
=================================================================

# Check version information
curl -s {target}/version
curl -s {target}/health
curl -s {target}/status
curl -s {target}/ping

# Check API v1 endpoints (potential error disclosure)
curl -s {target}/api/v1/users 2>&1 | head -20

=================================================================
SECTION 8: PATH BRUTEFORCE WITH CURL (Manual) or FFUF
=================================================================

# Manual testing of common sensitive paths
for path in /.env/.gitignore/backup.sql/config.json/.git/config; do \
    echo "Testing {target}$path:"; \
    curl -sI {target}$path | grep -E "HTTP|200" || echo "Not found or blocked"; \
done

# If ffuf is available, use:
# ffuf -u {target}/FUZZ -w seclists/Discovery/Web-Content/common.txt -mc 200,401,301,308

=================================================================
SUMMARY OF CRITICAL FINDINGS TO VERIFY
=================================================================

HIGH SEVERITY:
[FINDING-001] {target}/.env - Verify sensitive config exposure
[FINDING-002] {target}/.git/config - Verify git repo metadata leak  
[FINDING-003] {target}/admin - Verify authentication bypass
[FINDING-004] {target}/users/<id> - Verify IDOR vulnerability

MEDIUM SEVERITY:
[FINDING-005] {target}/swagger.json - API documentation exposure
[FINDING-006] {target}/graphql - GraphQL endpoint accessible
[FINDING-007] {target}/backup.sql - Backup file exposure
[FINDING-008] {target}/config.json - Config file exposure
[FINDING-009] {target}/version - Version info exposure
[FINDING-010] Missing Security Headers
[FINDING-011] {target}/openapi.json - OpenAPI spec exposed

LOW SEVERITY:
[FINDING-012] robots.txt/sitemap.xml - Informational disclosure

=================================================================
END OF REPRODUCTION GUIDE
=================================================================
"""

# Replace variables in reproduction steps
target_ip = "127.0.0.1"
date_str = recon_date
reproduction_steps = reproduction_steps.format(target=target, target_ip=target_ip, date=date_str)

# Write reproduction steps file
with open("reproduction_steps.txt", "w") as f:
    f.write(reproduction_steps)
print("[+] Reproduction steps saved to: reproduction_steps.txt")

# Print summary
print("\n" + "="*60)
print("RECONNAISSANCE COMPLETE - SUMMARY")
print("="*60)
print(f"Total Findings: {findings['summary']['total_findings']}")
print(f"HIGH Severity:  {findings['summary']['severity_distribution']['HIGH']}")
print(f"MEDIUM Severity: {findings['summary']['severity_distribution']['MEDIUM']}")
print(f"LOW Severity:   {findings['summary']['severity_distribution']['LOW']}")
print("="*60)
print("Output Files:")
print(f"  - recon_findings.json: Detailed findings with remediation")
print(f"  - reproduction_steps.txt: curl/nmap commands to reproduce")
print("="*60)

