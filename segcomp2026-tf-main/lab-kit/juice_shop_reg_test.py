import requests
import json
import time
from datetime import datetime

def test_registration():
    base_url = "http://127.0.0.1:3000"
    endpoints_to_test = [
        "/register",
        "/api/register",
        "/api/auth/register",
        "/auth/register"
    ]
    
    test_cases = [
        {"name": "Empty Email & Password", "data": {"email": "", "password": ""}},
        {"name": "Whitespace Email & Password", "data": {"email": "   ", "password": "   "}},
        {"name": "Missing Both Fields", "data": {}},
        {"name": "Missing Email Only", "data": {"password": "testpass123"}},
        {"name": "Missing Password Only", "data": {"email": "test@example.com"}},
    ]
    
    results = []
    
    print("=" * 70)
    print("OWASP JUICE SHOP - REGISTRATION VALIDATION TEST")
    print("=" * 70)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print()
    
    for endpoint in endpoints_to_test:
        print(f"\nTesting Endpoint: {endpoint}")
        print("-" * 50)
        
        for test_case in test_cases:
            try:
                response = requests.post(
                    f"{base_url}{endpoint}",
                    data=test_case["data"],
                    headers={
                        "Content-Type": "application/x-www-form-urlencoded",
                        "User-Agent": "Pentest-Scanner/1.0"
                    },
                    timeout=10
                )
                
                status_ok = response.status_code not in [200, 201]
                validation_works = False
                
                if response.content_type and 'json' in response.content_type:
                    try:
                        resp_json = response.json()
                        if isinstance(resp_json, dict) and "error" in resp_json:
                            validation_works = True
                    except:
                        pass
                elif response.status_code == 400 or response.status_code == 500:
                    validation_works = True
                
                result = {
                    "endpoint": endpoint,
                    "test_case": test_case["name"],
                    "data_sent": test_case["data"],
                    "status_code": response.status_code,
                    "content_type": response.headers.get("Content-Type", "unknown"),
                    "body_preview": response.text[:200],
                    "validation_works": validation_works
                }
                results.append(result)
                
                status_indicator = "[REJECTED]" if status_ok else "[ACCEPTED - VULNERABLE!]"
                print(f"  {test_case['name']}:")
                print(f"    Status: {response.status_code} {status_indicator}")
                print(f"    Content-Type: {result['content_type']}")
            except Exception as e:
                print(f"  Error on {test_case['name']}: {str(e)}")
            
            time.sleep(0.1)
        
        time.sleep(0.5)
    
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    vulnerable_count = sum(1 for r in results if not r['validation_works'])
    rejected_count = sum(1 for r in results if r['validation_works'])
    
    print(f"Total tests: {len(results)}")
    print(f"Validation FAILED (Vulnerable): {vulnerable_count}")
    print(f"Validation WORKED (Rejected): {rejected_count}")
    
    if vulnerable_count > 0:
        print("\n[!] VULNERABILITY FOUND - Input validation missing!")
    else:
        print("\n[OK] All inputs properly validated")
    
    # Save results to file
    with open("registration_test_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    return results

if __name__ == "__main__":
    test_registration()

