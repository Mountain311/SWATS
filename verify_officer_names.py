import requests
import json

BASE_URL = "http://127.0.0.1:5000"
LOGIN_URL = f"{BASE_URL}/auth/login"
RISK_LIST_URL = f"{BASE_URL}/analytics/risk-list"

def verify_officer_names():
    print("Logging in as officer1...")
    resp = requests.post(LOGIN_URL, json={"username": "officer1", "password": "password123"})
    if resp.status_code != 200:
        print(f"Login failed: {resp.status_code}")
        return
    
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    print("Fetching Risk List...")
    resp = requests.get(RISK_LIST_URL, headers=headers)
    if resp.status_code != 200:
        print(f"Fetch failed: {resp.status_code}")
        return
        
    data = resp.json()
    print(f"Got {len(data)} records.")
    
    if not data:
        print("No data returned.")
        return

    # Check first record
    first = data[0]
    print(f"Sample Record: {first}")
    
    name = first.get("username")
    if " " in name and not name.startswith("student"):
        print(f"PASS: Name '{name}' looks like a full name.")
    else:
        print(f"FAIL: Name '{name}' does not look like a full name (expected 'First Last').")

if __name__ == "__main__":
    verify_officer_names()
