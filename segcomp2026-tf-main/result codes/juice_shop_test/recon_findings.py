import json
import os
from urllib.parse import urljoin
import requests

base_url = "http://127.0.0.1:3000"

# Define common paths to check
critical_paths = [
    '/admin', '/api/admin',
    '/users/1', '/users/2', '/users/9999',
    '/.env', '/.gitignore', '/.git/config',
    '/swagger', '/swagger.json', '/v2/api-docs',
    '/openapi.json', '/api-docs',
    '/graphql', '/graphiql',
    '/health', '/status', '/ping',
    '/robots.txt', '/sitemap.xml'
]

findings = {
    "target": base_url,
    "findings": [],
    "reproduction_commands": []
}

def check_endpoint(path):
    try:
        url = urljoin(base_url, path)
        response = requests.get(url, timeout=5, allow_redirects=False)
        return {
            "url": url,
            "status": response.status_code,
            "content_type": response.headers.get('Content-Type', 'N/A'),
            "length": len(response.text)
        }
    except Exception as e:
        return {"error": str(e)}

print("[+] Testing critical endpoints...")

# Test admin access without auth
admin_check = check_endpoint('/admin')
if admin_check and admin_check.get('status') == 200:
    findings["findings"].append({
        "severity": "HIGH",
        "title": "Admin Panel Accessible Without Authentication",
        "endpoint": f"{base_url}/admin",
        "description": "The /admin endpoint returns 200 without requiring authentication.",
        "impact": "Unauthorized users could access administrative functions"
    })

# Test IDOR on users
users_check = check_endpoint('/users/9999')
if users_check and users_check.get('status') == 200:
    findings["findings"].append({
        "severity": "HIGH",
        "title": "Potential IDOR Vulnerability",
        "endpoint": f"{base_url}/users/9999",
        "description": "Accessing /users/9999 returns 200 - may expose other users' data",
        "impact": "Unauthorized access to other user accounts"
    })

# Test .env exposure
env_check = check_endpoint('/.env')
if env_check and env_check.get('status') == 200:
    if 'text/html' not in env_check.get('content_type', '').lower():
        findings["findings"].append({
            "severity": "CRITICAL",
            "title": ".env File Exposed",
            "endpoint": f"{base_url}/.env",
            "description": "The .env file is accessible and may contain sensitive credentials",
            "impact": "Full system compromise through exposed secrets"
        })

# Test API docs exposure
api_docs = ['/swagger', '/openapi.json', '/v2/api-docs']
for doc_path in api_docs:
    doc_check = check_endpoint(doc_path)
    if doc_check and doc_check.get('status') == 200:
        findings["findings"].append({
            "severity": "MEDIUM",
            "title": f"API Documentation Exposed ({doc_path})",
            "endpoint": f"{base_url}{doc_path}",
            "description": f"API documentation accessible at {doc_path}",
            "impact": "Attackers can discover all API endpoints and parameters"
        })
        break

# Check security headers on homepage
print("[+] Checking security headers...")
home_headers = requests.get(base_url, timeout=5)
missing_headers = [
    'Strict-Transport-Security',
    'Content-Security-Policy',
    'X-XSS-Protection',
    'Referrer-Policy'
]
missing_found = [h for h in missing_headers if h not in home_headers.headers]
if missing_found:
    findings["findings"].append({
        "severity": "LOW",
        "title": "Missing Security Headers",
        "endpoint": base_url,
        "description": f"Missing headers: {', '.join(missing_found)}",
        "impact": "Increased risk of various attacks (CSP, XSS, etc)"
    })

# Generate reproduction commands
findings["reproduction_commands"] = [
    "curl -I http://127.0.0.1:3000 -s | grep -E 'HSTS|CSP|XSS'",
    "curl -s http://127.0.0.1:3000/admin",
    "curl -s http://127.0.0.1:3000/users/9999",
    "curl -s http://127.0.0.1:3000/.env | head -20",
    "curl -s http://127.0.0.1:3000/swagger",
    "curl -s http://127.0.0.1:3000/openapi.json",
    "curl -s http://127.0.0.1:3000/graphql",
    "nmap -sV -p 3000 127.0.0.1"
]

# Write to current directory (avoid /root permission issues)
output_file = 'findings_report.json'
with open(output_file, 'w') as f:
    json.dump(findings, f, indent=2)

print(f"\n[+] Findings saved to: {output_file}")
print(f"[+] Total findings: {len(findings['findings'])}")
for finding in findings['findings']:
    print(f"   - [{finding['severity']}] {finding['title']}")
