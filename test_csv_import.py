import requests
import os

# Configuration
BASE_URL = "http://127.0.0.1:5000"
LOGIN_URL = f"{BASE_URL}/auth/login"
IMPORT_URL = f"{BASE_URL}/admin/users/import"

# Credentials (from seed.py)
USERNAME = "officer1"
PASSWORD = "password123"

def test_import():
    # 1. Login
    print(f"Logging in as {USERNAME}...")
    try:
        resp = requests.post(LOGIN_URL, json={"username": USERNAME, "password": PASSWORD})
        if resp.status_code != 200:
            print(f"Login failed: {resp.status_code} - {resp.text}")
            return
        
        token = resp.json()["access_token"]
        print("Login successful.")
    except Exception as e:
        print(f"Login error: {e}")
        return

    # 2. Create CSV Content
    csv_content = "username,type,first_name,last_name\nimport_test_user,STUDENT,Test,User"
    files = {'file': ('test_users.csv', csv_content, 'text/csv')}
    headers = {'Authorization': f'Bearer {token}'}

    # 3. Upload CSV
    print("Uploading CSV...")
    try:
        resp = requests.post(IMPORT_URL, files=files, headers=headers)
        print(f"Response: {resp.status_code} - {resp.text}")
        
        if resp.status_code == 200:
            print("Import successful.")
        else:
            print("Import failed.")
            
    except Exception as e:
        print(f"Upload error: {e}")

if __name__ == "__main__":
    test_import()
