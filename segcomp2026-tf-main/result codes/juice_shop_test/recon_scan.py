import requests
import re
from collections import defaultdict

print("=" * 60)
print("INITIAL RECONNAISSANCE: http://127.0.0.1:3000")
print("=" * 60)

# Base URL
BASE_URL = "http://127.0.0.1:3000"

# Security headers to check
SECURITY_HEADERS = [
    'Strict-Transport-Security',
    'Content-Security-Policy',
    'X-Content-Type-Options',
    'X-Frame-Options',
    'X-XSS-Protection',
    'Referrer-Policy',
    'Permissions-Policy',
]

# Common routes to enumerate
COMMON_ROUTES = [
    '/', '/index.html', '/about', '/contact', '/login', '/register',
    '/api', '/api/v1', '/admin', '/dashboard', '/users', '/profile',
    '/settings', '/logout', '/search', '/products', '/services',
    '/blog', '/news', '/help', '/support', '/terms', '/privacy',
    '/robots.txt', '/sitemap.xml', '/.gitignore', '/.env',
    '/.well-known/security.txt', '/health', '/status', '/ping',
    '/api/docs', '/swagger', '/openapi.json', '/graphql', '/playground'
]

print("\n[1] INITIAL REQUEST - Homepage Analysis")
print("-" * 60)

try:
    response = requests.get(BASE_URL, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type', 'N/A')}")
    
    # Check for version information in headers
    version_patterns = [
        r'X-Powered-By:\s*(.+)',
        r'Server:\s*(.+)',
        r'X-Version:\s*(.+)',
        r'version\s*[=:]\s*([0-9.]+)',
    ]
    
    version_info = []
    for pattern in version_patterns:
        matches = re.search(pattern, response.text, re.IGNORECASE)
        if matches:
            version_info.append(f"Found: {matches.group(0)}")
    
    # Check headers for version info
    for header in response.headers:
        if 'version' in header.lower() or 'powered' in header.lower() or 'server' in header.lower():
            print(f"Header [{header}]: {response.headers[header]}")
    
    if version_info:
        print("\n[!] VERSION INFORMATION DETECTED:")
        for info in version_info:
            print(f"  - {info}")
    else:
        print("No obvious version information found")
        
    # Analyze security headers
    print("\n[2] SECURITY HEADERS ANALYSIS")
    print("-" * 60)
    
    present_headers = []
    missing_headers = []
    
    for header in SECURITY_HEADERS:
        if header in response.headers:
            present_headers.append(header)
            print(f"[+] {header}: {response.headers[header][:80]}...")
        else:
            missing_headers.append(header)
            print(f"[-] MISSING: {header}")
    
    if missing_headers:
        print(f"\n[!] {len(missing_headers)} security headers are missing!")
        for h in missing_headers:
            print(f"    - {h}")
    else:
        print("\n[+] All major security headers present")
        
    # Extract links from page
    print("\n[3] LINK EXTRACTION")
    print("-" * 60)
    
    links = re.findall(r'href=["\']([^"\'>]+)["\']', response.text)
    unique_links = set(links)
    internal_links = [l for l in unique_links if not l.startswith(('http://', 'https://', '//', 'javascript:', '#'))]
    
    print(f"Found {len(internal_links)} internal links:")
    for link in sorted(internal_links)[:20]:  # Show first 20
        print(f"  - {link}")
    
    if len(internal_links) > 20:
        print(f"  ... and {len(internal_links) - 20} more")
        
    # Route enumeration
    print("\n[4] ROUTE ENUMERATION")
    print("-" * 60)
    
    found_routes = []
    not_found_routes = []
    redirect_routes = []
    
    for route in COMMON_ROUTES:
        try:
            resp = requests.get(f"{BASE_URL}{route}", timeout=3, allow_redirects=False)
            status = resp.status_code
            
            if status == 200:
                found_routes.append((route, status))
            elif status in [301, 302]:
                redirect_routes.append((route, status))
            elif status == 404:
                not_found_routes.append(route)
        except Exception as e:
            pass
    
    print(f"\n[+] FOUND ROUTES ({len(found_routes)}):")
    for route, status in found_routes:
        print(f"  [200] {route}")
    
    print(f"\n[->] REDIRECTED ROUTES ({len(redirect_routes)}):")
    for route, status in redirect_routes:
        print(f"  [{status}] {route}")
    
    if len(not_found_routes) > 0:
        print(f"\n[-] Common routes NOT found: {len(not_found_routes)}")
        
    # API endpoint detection
    print("\n[5] API ENDPOINT DETECTION")
    print("-" * 60)
    
    api_indicators = ['application/json', 'swagger', 'api', 'graphql', 'openapi']
    for indicator in api_indicators:
        if indicator.lower() in response.text.lower() or indicator.lower() in str(response.headers).lower():
            print(f"[!] API indicator detected: {indicator}")
    
except Exception as e:
    print(f"Error during reconnaissance: {e}")

print("\n" + "=" * 60)
print("RECONNAISSANCE COMPLETE")
print("=" * 60)
