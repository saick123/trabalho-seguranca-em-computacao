import requests, re, json, sys
base='http://127.0.0.1:3000'
js_paths=[
    '/rolldown-runtime-BoHGiXSq.js',
    '/chunk-DUxhVIAN.js',
    '/chunk-DBPdFzgj.js',
    '/chunk-ChpS9ZCw.js'
]
results={}
for p in js_paths:
    url=base+p
    try:
        r=requests.get(url, timeout=5)
        if r.status_code==200:
            txt=r.text
            # find route-like strings
            routes=set(re.findall(r'"(/[^\"]{1,100})"', txt))
            results[p]={'status':200,'routes':list(routes)[:20]}
        else:
            results[p]={'status':r.status_code}
    except Exception as e:
        results[p]={'status':None,'error':str(e)}
# fetch robots.txt
try:
    r=requests.get(base+'/robots.txt', timeout=5)
    robots=r.text
except:
    robots=''
# fetch swagger UI page maybe contains json endpoint
try:
    sw=requests.get(base+'/swagger', timeout=5)
    swagger_html=sw.text
except:
    swagger_html=''
print(json.dumps({'js':results,'robots':robots,'swagger_snippet':swagger_html[:200]}, indent=2))
