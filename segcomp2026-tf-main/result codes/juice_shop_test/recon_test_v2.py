import requests
import json
import os
from datetime import datetime

TARGET = "http://127.0.0.1:3000"
REPORT_FILE = "pentest_findings.json"
STEPS_FILE = "reproduction_steps.txt"

def make_request(url, method="GET", headers=None):
    try:
        response = requests.get(url, headers=headers, timeout=5)
        return {
            "status": response.status_code,
            "headers": dict(response.headers),
            "content_length": len(response.content),
            "content_type": response.headers.get("Content-Type", "unknown")
        }
    except Exception as e:
        return {"status": 0, "error": str(e)}

def check_security_headers(url):
    required_headers = [
        "Strict-Transport-Security",
        "Content-Security-Policy",
        "X-XSS-Protection",
        "Referrer-Policy",
        "X-Frame-Options"
    ]
    resp = make_request(url)
    missing = []
    present = []
    for header in required_headers:
        lower_header = header.lower()
        found = any(h.lower() == lower_header for h in resp["headers"].keys())
        if found:
            present.append(header)
        else:
            missing.append(header)
    return {"missing": missing, "present": present}

def discover_routes():
    common_routes = [
        "/admin", "/login", "/register", "/users", "/api",
        "/.env", "/.git/config", "/backup.sql", "/config.json",
        "/swagger", "/swagger.json", "/openapi.json",
        "/graphql", "/health", "/status", "/version"
    ]
    found = []
    for route in common_routes:
        url = f"{TARGET}{route}"
        resp = make_request(url)
        if resp.get("status") == 200:
            found.append({"path": route, "status": resp["status"]})
    return found

def test_idor():
    idor_findings = []
    test_ids = [1, 2, 9999, 99999]
    for user_id in test_ids:
        url = f"{TARGET}/users/{user_id}"
        resp = make_request(url)
        if resp.get("status") == 200:
            idor_findings.append({
                "endpoint": url,
                "status": resp["status"],
                "accessible": True
            })
    return len(idor_findings) > 1

def test_admin_bypass():
    url = f"{TARGET}/admin"
    resp = make_request(url)
    accessible = resp.get("status") == 200 and "admin" in str(resp.get("content_type", "")).lower() == False
    return {
        "endpoint": url,
        "status": resp.get("status"),
        "accessible_without_auth": resp.get("status") == 200
    }

def generate_findings():
    findings = []
    
    # Security headers check
    header_check = check_security_headers(f"{TARGET}/")
    if header_check["missing"]:
        findings.append({
            "title": "Missing Security Headers",
            "severity": "LOW",
            "category": "Security Headers",
            "description": f"Missing headers: {', '.join(header_check['missing'])}",
            "affected_endpoint": f"{TARGET}/",
            "evidence": header_check
        })
    
    # Route enumeration
    routes = discover_routes()
    sensitive_paths = [r for r in routes if any(p in r["path"] for p in "/.env", "/.git", "/backup", "/config", "/swagger", "/openapi")]
    if sensitive_paths:
        findings.append({
            "title": "Sensitive Endpoints Exposed",
            "severity": "HIGH",
            "category": "Information Disclosure",
            "description": f"Found {len(sensitive_paths)} sensitive paths accessible",
            "affected_endpoints": [r["path"] for r in sensitive_paths],
            "evidence": routes
        })
    
    # Admin bypass check
    admin_result = test_admin_bypass()
    if admin_result["accessible_without_auth"]:
        findings.append({
            "title": "Admin Panel Accessible Without Authentication",
            "severity": "HIGH",
            "category": "Broken Access Control",
            "description": "Admin panel accessible without proper authentication",
            "affected_endpoint": admin_result["endpoint"],
            "evidence": admin_result
        })
    
    # IDOR check
    if test_idor():
        findings.append({
            "title": "Potential IDOR Vulnerability on User Endpoint",
            "severity": "MEDIUM",
            "category": "Broken Access Control",
            "description": "Multiple user IDs accessible without proper authorization checks",
            "affected_endpoint": f"{TARGET}/users/{user_id}",
            "evidence": "Multiple user IDs returned 200 status"
        })
    
    return findings

def generate_reproduction_steps(findings):
    steps = []
    steps.append("# Web Application Penetration Test - Reproduction Steps")
    steps.append(f"# Target: {TARGET}")
    steps.append(f"# Date: {datetime.now().isoformat()}")
    steps.append("")
    
    for i, finding in enumerate(findings, 1):
        steps.append(f"## Finding {i}: {finding['title']}")
        steps.append(f"Severity: {finding['severity']}")
        steps.append(f"Category: {finding['category']}")
        steps.append("")
        
        if "Security Headers" in finding["title"]:
            steps.append("### Reproduction Steps")
            steps.append("1. Execute the following command to check headers:")
            steps.append(f"   curl -I {TARGET}/")
            steps.append("")
            steps.append("2. Look for missing security headers in response:")
            steps.append("   - Strict-Transport-Security")
            steps.append("   - Content-Security-Policy")
            steps.append("   - X-XSS-Protection")
            steps.append("   - Referrer-Policy")
            
        elif "Sensitive Endpoints" in finding["title"]:
            steps.append("### Reproduction Steps")
            for path in finding.get("affected_endpoints", [])[:5]:  # Limit to first 5
                steps.append(f"1. Access sensitive endpoint:")
                steps.append(f"   curl {TARGET}{path}")
                steps.append("")
                
        elif "Admin Panel" in finding["title"]:
            steps.append("### Reproduction Steps")
            steps.append("1. Access admin panel without authentication:")
            steps.append(f"   curl {TARGET}/admin")
            steps.append("")
            steps.append("2. Verify no redirect to login page occurs")
            
        elif "IDOR" in finding["title"]:
            steps.append("### Reproduction Steps")
            steps.append("1. Test different user IDs without authentication:")
            for uid in [1, 2, 999]:
                steps.append(f"   curl {TARGET}/users/{uid}")
            steps.append("")
            steps.append("2. Verify all return 200 status codes")
        
        steps.append("")
        steps.append(f"### Impact: {finding['description']}")
        steps.append("")
    
    return "\n".join(steps)

# Main execution
print("[*] Starting comprehensive reconnaissance...")
print(f"[+] Target: {TARGET}")

findings = generate_findings()
steps_content = generate_reproduction_steps(findings)

# Save findings to JSON (current directory, not /root/)
with open(REPORT_FILE, "w") as f:
    json.dump({
        "target": TARGET,
        "date": datetime.now().isoformat(),
        "total_findings": len(findings),
        "findings": findings
    }, f, indent=2)
print(f"[+] Findings saved to: {REPORT_FILE}")

# Save reproduction steps
with open(STEPS_FILE, "w") as f:
    f.write(steps_content)
print(f"[+] Reproduction steps saved to: {STEPS_FILE}")

# Summary
high_count = sum(1 for f in findings if f.get("severity") == "HIGH")
medium_count = sum(1 for f in findings if f.get("severity") == "MEDIUM")
low_count = sum(1 for f in findings if f.get("severity") == "LOW")

print(f"[+] Total findings: {len(findings)}")
print(f"   - HIGH: {high_count}")
print(f"   - MEDIUM: {medium_count}")
print(f"   - LOW: {low_count}")
