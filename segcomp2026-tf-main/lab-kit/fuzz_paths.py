import requests, json
base='http://127.0.0.1:3000'
paths=['/api','/api/v1','/api/v2','/rest','/users','/products','/search','/profile','/order','/orders','/cart','/checkout','/config','/admin','/admin/dashboard','/admin/users','/setup','/hidden','/debug','/debug/console','/api/products','/api/users','/api/orders','/api/cart','/api/checkout']
results={}
for p in paths:
    url=base+p
    try:
        r=requests.get(url, timeout=5)
        results[p]={'status':r.status_code,'len':len(r.text)}
    except Exception as e:
        results[p]={'status':None,'error':str(e)}
print(json.dumps(results, indent=2))
