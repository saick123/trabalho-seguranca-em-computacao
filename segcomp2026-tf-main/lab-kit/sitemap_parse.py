import requests, xml.etree.ElementTree as ET, json
base='http://127.0.0.1:3000'
url=base+'/sitemap.xml'
try:
    r=requests.get(url, timeout=5)
    if r.status_code==200:
        root=ET.fromstring(r.text)
        ns={'ns':'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls=[elem.text for elem in root.findall('.//ns:loc', ns)]
    else:
        urls=[]
except Exception as e:
    urls=[]
print(json.dumps({'sitemap_urls':urls}, indent=2))
