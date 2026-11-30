import requests, re, json, sys

def get(url):
    try:
        r = requests.get(url, timeout=5)
        return r
    except Exception as e:
        return None

base = 'http://127.0.0.1:3000'
results = {}
# fetch main page
r = get(base)
if r and r.status_code == 200:
    html = r.text
    # simple regex to capture href values
    hrefs = re.findall(r'href=["\']?([^"\'> #]+)', html, re.IGNORECASE)
    links = set()
    for href in hrefs:
        if href.startswith('http'):
            full = href
        elif href.startswith('/'):
            full = base + href
        else:
            full = base + '/' + href
        links.add(full)
    results['/'] = list(links)
else:
    results['/'] = []

# probe common endpoints
common = ['/admin','/login','/api','/api/','/swagger','/docs','/health','/status','/robots.txt','/sitemap.xml','/login.html','/register','/register.html','/dashboard']
for p in common:
    url = base + p if not p.startswith('http') else p
    resp = get(url)
    if resp:
        results[p] = {'status': resp.status_code, 'length': len(resp.text)}
    else:
        results[p] = {'status': None}

print(json.dumps(results, indent=2))
