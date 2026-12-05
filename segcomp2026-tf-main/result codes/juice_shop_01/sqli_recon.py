import requests
from urllib.parse import urljoin
import sys

# Target application
BASE_URL = "http://127.0.0.1:3000"
LOGIN_URL = "http://127.0.0.1:3000/login"

def fetch_page(url):
    """Fetch a page and return response details"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Connection': 'close'
        }
        resp = requests.get(url, headers=headers, timeout=10, allow_redirects=False)
        return {
            'status_code': resp.status_code,
            'headers': dict(resp.headers),
            'content': resp.text[:5000],  # First 5KB
            'redirect': resp.is_redirect,
            'location': resp.headers.get('Location', None)
        }
    except Exception as e:
        return {'error': str(e)}

print("=" * 60)
print("STEP 1: Reconnaissance - Fetching login page")
print("=" * 60)

login_resp = fetch_page(LOGIN_URL)

if 'error' in login_resp:
    print(f"ERROR: {login_resp['error']}")
else:
    print(f"Status Code: {login_resp['status_code']}")
    print(f"Is Redirect: {login_resp['redirect']}")
    if login_resp.get('location'):
        print(f"Redirect to: {login_resp['location']}")
    
    print("\n--- Headers ---")
    for key, value in list(login_resp['headers'].items())[:10]:
        print(f"  {key}: {value}")
    
    print("\n--- Page Content (first 2KB) ---")
    content = login_resp.get('content', '')
    
    # Look for form structure
    if '<form' in content.lower():
        print("[+] Form found on page")
        
        # Check for input fields
        if 'name="user' in content or 'name="username' in content:
            print('[+] Username field detected')
        if 'name="pass' in content or 'type="password"' in content.lower():
            print('[+] Password field detected')
        
        # Check for action attribute
        if 'action=' in content:
            print("[+] Form has action attribute")
    
    # Look for interesting endpoints in JS or links
    import re
    patterns = [
        r'/api[^\s"\']+',
        r'\/admin[^\s"\']*',
        r'\.js$',
        r'id=[^&"\']+'
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, content)
        if matches:
            print(f"\n[+] Found matches for '{pattern}': {matches[:5]}")
    
    # Save login page HTML
    with open('/tmp/login_page.html', 'w') as f:
        f.write(content)
    print("\n[*] Login page saved to /tmp/login_page.html")

print("\n" + "=" * 60)
print("STEP 2: Test root endpoint")
print("=" * 60)

root_resp = fetch_page(BASE_URL)
if 'error' not in root_resp:
    print(f"Root Status Code: {root_resp['status_code']}")
    content = root_resp.get('content', '')
    
    if 'login' in content.lower():
        print("[+] Login prompt found on root")
    elif 'welcome' in content.lower() or 'dashboard' in content.lower():
        print("[+] Authenticated/dashboard content detected")

