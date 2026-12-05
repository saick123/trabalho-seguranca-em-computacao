import requests

def check_endpoint(url):
    try:
        response = requests.get(url, timeout=5)
        return {
            'url': url,
            'status': response.status_code,
            'headers': dict(response.headers),
            'content_length': len(response.text),
            'first_200_chars': response.text[:200] if response.text else ''
        }
    except Exception as e:
        return {'url': url, 'error': str(e)}

base_url = 'http://127.0.0.1:3000'
critical_endpoints = [
    f'{base_url}/.env',
    f'{base_url}/.gitignore',
    f'{base_url}/swagger',
    f'{base_url}/openapi.json',
    f'{base_url}/graphql',
]

print("Checking critical endpoints...\n")
for ep in critical_endpoints:
    result = check_endpoint(ep)
    print(f"Endpoint: {result['url']}")
    if 'status' in result:
        print(f"Status: {result['status']}")
        print(f"Content-Type: {result['headers'].get('Content-Type', 'N/A')}")
        if result.get('first_200_chars'):
            print("Sample content:")
            print(result['first_200_chars'])
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
    print("-" * 50)

# Check security headers on main page
print("\nChecking security headers on homepage...\n")
hp = check_endpoint(base_url)
if 'status' in hp:
    missing_headers = []
    required = ['Strict-Transport-Security', 'Content-Security-Policy', 'X-XSS-Protection']
    for hdr in required:
        if not hp['headers'].get(hdr):
            missing_headers.append(hdr)
    print(f"Missing headers: {missing_headers}")

print("\nReproduction Steps File Generation")
print("Writing steps.txt...")
with open('steps.txt', 'w') as f:
    f.write("### Security Header Checks\n")
    f.write("curl -I http://127.0.0.1:3000 | grep -iE '(Strict-Transport|Content-Security|X-XSS)'")
    f.write("\n\n### Access Sensitive Endpoints\n")
    f.write(f"curl http://127.0.0.1:3000/.env\n")
    f.write(f"curl http://127.0.0.1:3000/.gitignore\n")
    f.write("\n### API Discovery\n")
    f.write(f"curl -s http://127.0.0.1:3000/openapi.json | jq .\n")
    f.write("\n### Nmap Scan for Port/Service Info\n")
    f.write("nmap -p 3000 --script=http-headers 127.0.0.1\n")
