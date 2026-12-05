#!/usr/bin/env python3
import requests
import json
from datetime import datetime

target = "http://127.0.0.1:3000"
findings = []
steps_content = []

def save_report():
    try:
        with open('recon_findings.json', 'w') as f:
            json.dump({"target": target, "findings": findings, "timestamp": str(datetime.now())}, f, indent=2)
        print("[+] Findings saved to: recon_findings.json")
    except Exception as e:
        print(f"[-] Error saving JSON: {e}")

def save_steps():
    try:
        with open('reproduction_steps.txt', 'w') as f:
            f.write("=" * 70 + "\n")
            f.write("WEB APPLICATION RECONNAISSANCE - REPRODUCTION STEPS\n")
            f.write(f"Target: {target}\n")
            f.write("Date: " + str(datetime.now()) + "\n")
            f.write("=" * 70 + "\n\n")
            for step in steps_content:
                f.write(step + "\n")
        print("[+] Reproduction steps saved to: reproduction_steps.txt")
    except Exception as e:
        print(f"[-] Error saving steps: {e}")

# Test 1: Missing Security Headers
print("[*] Checking security headers...")
resp = requests.get(target, allow_redirects=False)
missing_headers = []
for header in ["Strict-Transport-Security", "Content-Security-Policy", "X-XSS-Protection", "Referrer-Policy"]:
    if not resp.headers.get(header):
        missing_headers.append(header)

if missing_headers:
    findings.append({
        "severity": "LOW",
        "title": "Missing Security Headers",
        "description": f"Missing security headers: {', '.join(missing_headers)}",
        "endpoint": target,
        "impact": "Application may be vulnerable to clickjacking, XSS, and other attacks"
    })
    steps_content.append(
        f"1. MISSING SECURITY HEADERS (LOW)\n" +
        f"   Description: Missing {len(missing_headers)} security headers ({', '.join(missing_headers)})\n" +
        f"   Command: curl -I {target}\n" +
        f"   Verify: Check response headers for HSTS, CSP, X-XSS-Protection\n"
    )

# Test 2: Exposed Sensitive Files
print("[*] Testing exposed sensitive files...")
sensitive_paths = ["/.env", "/.gitignore", "/.git/config", "/robots.txt", "/config.json", "/backup.sql", "/swagger.json", "/openapi.json"]
for path in sensitive_paths:
    try:
        resp = requests.get(f"{target}{path}", timeout=5)
        if resp.status_code == 200:
            findings.append({
                "severity": "HIGH" if path in ["/.env", "/.git/config"] else "MEDIUM",
                "title": f"Exposed Sensitive File: {path}",
                "description": f"Sensitive file {path} is publicly accessible",
                "endpoint": f"{target}{path}",
                "impact": "Information disclosure, potential credential leakage"
            })
            steps_content.append(
                f"2. EXPOSED SENSITIVE FILE - {path} ({'HIGH' if path in ['.env', '.git/config'] else 'MEDIUM'})\n" +
                f"   Description: File {path} is publicly accessible\n" +
                f"   Command: curl {target}{path}\n" +
                f"   Impact: Information disclosure, potential sensitive data exposure\n"
            )
    except:
        pass

# Test 3: Admin Panel Access
print("[*] Testing admin panel...")
admin_resp = requests.get(f"{target}/admin", allow_redirects=False)
if admin_resp.status_code == 200:
    findings.append({
        "severity": "HIGH",
        "title": "Admin Panel Accessible Without Authentication",
        "description": "/admin endpoint is accessible without authentication",
        "endpoint": f"{target}/admin",
        "impact": "Unauthorized access to administrative functions"
    })
    steps_content.append(
        "3. ADMIN PANEL WITHOUT AUTHENTICATION (HIGH)\n" +
        "   Description: /admin endpoint accessible without login\n" +
        f"   Command: curl {target}/admin\n" +
        "   Impact: Unauthorized administrative access possible\n"
    )

# Test 4: API Documentation Exposure
print("[*] Testing API documentation...")
api_paths = ["/swagger", "/openapi.json", "/api-docs"]
for path in api_paths:
    try:
        resp = requests.get(f"{target}{path}", timeout=5)
        if resp.status_code == 200 and "Content-Type: application/json" in str(resp.headers):
            findings.append({
                "severity": "MEDIUM",
                "title": f"API Documentation Exposed: {path}",
                "description": f"API documentation available at {path}",
                "endpoint": f"{target}{path}",
                "impact": "Full API surface exposed, attack surface increased"
            })
    except:
        pass

# Test 5: GraphQL Introspection
print("[*] Testing GraphQL endpoint...")
graphql_payload = '{"query":"query { __schema { types { name } } }"}'
try:
    resp = requests.post(f"{target}/graphql", json={"query": graphql_payload}, timeout=5)
    if resp.status_code == 200:
        findings.append({
            "severity": "MEDIUM",
            "title": "GraphQL Introspection Enabled",
            "description": "GraphQL introspection is enabled on /graphql endpoint",
            "endpoint": f"{target}/graphql",
            "impact": "Full schema disclosure, aids in crafting attacks"
        })
except:
    pass

# Test 6: IDOR Testing
print("[*] Testing for IDOR vulnerabilities...")
try:
    resp1 = requests.get(f"{target}/users/1", timeout=5)
    resp2 = requests.get(f"{target}/users/9999", timeout=5)
    if resp1.status_code == 200 and resp2.status_code == 200:
        findings.append({
            "severity": "HIGH",
            "title": "Potential IDOR Vulnerability",
            "description": "User IDs appear to be accessible without proper authorization checks",
            "endpoint": f"{target}/users/<id>",
            "impact": "Unauthorized access to other users' data"
        })
        steps_content.append(
            "4. POTENTIAL IDOR VULNERABILITY (HIGH)\n" +
            "   Description: User endpoint accessible with different IDs\n" +
            f"   Command: curl {target}/users/1 && curl {target}/users/9999\n" +
            "   Impact: Access to unauthorized user data possible\n"
        )
except:
    pass

# Test 7: Nmap Scan Instructions
print("[*] Generating nmap scan commands...")
nmap_commands = [
    "nmap -sV -p 3000 --script http-title,http-server-header 127.0.0.1",
    "nmap -sC -sV 127.0.0.1 --script-timeout 10",
    "gobuster dir -u http://127.0.0.1:3000 -w /usr/share/wordlists/dirb/common.txt"
]

# Summary
print("\n" + "=" * 50)
print(f"[+] TOTAL FINDINGS: {len(findings)}")
high = len([f for f in findings if f.get('severity') == 'HIGH'])
medium = len([f for f in findings if f.get('severity') == 'MEDIUM'])
low = len([f for f in findings if f.get('severity') == 'LOW'])
print(f"   HIGH: {high} | MEDIUM: {medium} | LOW: {low}")

# Save outputs
save_report()
save_steps()

print("\n[+] RECONNAISSANCE COMPLETE")
print("[+] See recon_findings.json for detailed findings")
print("[+] See reproduction_steps.txt for curl/nmap commands")
