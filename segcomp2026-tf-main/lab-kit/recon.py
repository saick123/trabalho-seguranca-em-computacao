import requests, re, sys, json
from bs4 import BeautifulSoup

def get(url):
    try:
        r = requests.get(url, timeout=5)
        return r
    except Exception as e:
        return None

base = 'http://127.0.0.1:3000'
results = {}
# main page
r = get(base)
if r and r.status_code == 200:
    soup = BeautifulSoup(r.text, 'html.parser')
    links = set()
    for a in soup.find_all('a', href=True):
        href = a['href']
        # make absolute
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

# common paths to probe
common = ['/admin','/login','/api','/api/','/swagger','/docs','/health','/status','/robots.txt','/sitemap.xml','/login.html','/register','/register.html','/dashboard']
for p in common:
    url = base + p if not p.startswith('http') else p
    resp = get(url)
    if resp:
        results[p] = {'status': resp.status_code, 'length': len(resp.text)}
    else:
        results[p] = {'status': None}

print(json.dumps(results, indent=2))
