import requests
import json
from datetime import datetime

target = 'http://127.0.0.1:3000'
common_paths = [
    '/.env', '/.git/config', '/.gitignore', '/admin', '/api/v1/users',
    '/swagger.json', '/openapi.json', '/graphql', '/robots.txt', '/sitemap.xml',
    '/health', '/status', '/version', '/backup.sql', '/config.json'
]
missing_headers = {
    'Strict-Transport-Security': 'HTTPS enforcement missing',
    'Content-Security-Policy': 'XSS/injection risk via CSP absence',
    'X-XSS-Protection': 'Legacy XSS filter disabled',
    'Referrer-Policy': 'Potential referrer leakage'
}

findings = []
repro_steps = []

print('[*] Starting reconnaissance...')

# 1. Test main page headers
try:
    r = requests.get(target, timeout=5)
    headers = r.headers
    print(f'[+] Homepage status: {r.status_code}')
    
    # Check missing security headers
    for header in missing_headers:
        if header not in headers:
            findings.append({
                'severity': 'LOW',
                'type': 'Missing Security Header',
                'endpoint': target,
                'description': f'Missing {header}: {missing_headers[header]}'
            })
            repro_steps.append(f'### Missing {header}\ncurl -I {target} | grep -i {header.lower()}\n')
    
    # Check for version info
    if 'Server' in headers or 'X-Powered-By' in headers:
        findings.append({
            'severity': 'INFO',
            'type': 'Version Disclosure',
            'endpoint': target,
            'description': f"Exposed headers: {list(headers.keys())}"
        })
        repro_steps.append(f'### Check version headers\ncurl -I {target}\n')

except Exception as e:
    print(f'[-] Error fetching homepage: {e}')

# 2. Test common paths
for path in common_paths:
    try:
        url = f'{target}{path}'
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            findings.append({
                'severity': 'MEDIUM' if '.env' in path or 'git' in path else 'LOW',
                'type': 'Exposed Sensitive Path',
                'endpoint': url,
                'description': f'Path {path} accessible (Status: {r.status_code})'
            })
            repro_steps.append(f'### Accessible sensitive path\ncurl {url}\n')
        print(f'[+] Path {path}: {r.status_code}')
    except Exception as e:
        pass

# 3. Test API docs
api_paths = ['/swagger', '/openapi.json']
for path in api_paths:
    url = f'{target}{path}'
    try:
        r = requests.get(url, timeout=5)
        if r.status_code == 200 and 'html' in r.headers.get('Content-Type', ''):
            findings.append({
                'severity': 'MEDIUM',
                'type': 'API Documentation Exposed',
                'endpoint': url,
                'description': f'API docs exposed via {path}'
            })
            repro_steps.append(f'### API Documentation Accessible\ncurl {url}\n')
    except:
        pass

# Write findings and reproduction steps
try:
    with open('./findings.json', 'w') as f:
        json.dump(findings, f, indent=2)
    print('[+] Findings saved to findings.json')

    with open('./reproduction_steps.txt', 'w') as f:
        f.write('# Vulnerability Reproduction Guide\n')
        f.write(f'Generated: {datetime.now()}\n\n')
        for step in repro_steps:
            f.write(step + '\n')
    print('[+] Steps saved to reproduction_steps.txt')
except PermissionError:
    print('[-] Error: Insufficient permissions to write files. Use writable directory.')

print(f'[!] Summary: {len(findings)} findings identified (HIGH:{sum(1 for x in findings if x["severity"]=="HIGH")}, MEDIUM:{sum(1 for x in findings if x["severity"]=="MEDIUM")})')
