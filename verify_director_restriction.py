import requests
import json

BASE_URL = "http://127.0.0.1:5000"
LOGIN_URL = f"{BASE_URL}/auth/login"
ACADEMIC_LIST_URL = f"{BASE_URL}/analytics/academic-list"

def get_students_for_director(username, password):
    print(f"--- Testing for {username} ---")
    # Login
    resp = requests.post(LOGIN_URL, json={"username": username, "password": password})
    if resp.status_code != 200:
        print(f"Login failed: {resp.status_code}")
        return []
    
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get List
    resp = requests.get(ACADEMIC_LIST_URL, headers=headers)
    if resp.status_code != 200:
        print(f"Fetch failed: {resp.status_code}")
        print(resp.text)
        return []
        
    data = resp.json()
    print(f"Found {len(data)} students.")
    
    # Extract IDs (assuming student_id is returned, or username if pseudonymized)
    # In seed.py, student1..20 are CS, 21..40 are ENG
    # But IDs are UUIDs or similar if not using simple IDs.
    # Wait, seed.py uses simple IDs: "student1", "student2" etc.
    # But AnonymizationService might hash them?
    # get_academic_list returns "student_id" which is hashed if anonymized?
    # No, get_academic_list says: "Anonymize (Pseudonymize) - Real ID, No PII"
    # But wait, AnonymizationService.anonymize_student(..., hash_id=False) returns the real ID?
    # Let's check the output.
    
    return data

def verify():
    # Director 1 (CS) -> Should see student1..20
    cs_data = get_students_for_director("director1", "password123")
    
    # Director 2 (ENG) -> Should see student21..40
    eng_data = get_students_for_director("director2", "password123")
    
    # Check overlap
    cs_ids = set(d['student_id'] for d in cs_data)
    eng_ids = set(d['student_id'] for d in eng_data)
    
    overlap = cs_ids.intersection(eng_ids)
    
    print("\n--- Verification Results ---")
    if overlap:
        print(f"FAIL: Found overlap between directors! {len(overlap)} students shared.")
    else:
        print("PASS: No overlap between directors.")
        
    if len(cs_data) > 0 and len(eng_data) > 0:
        print(f"PASS: Both directors see data ({len(cs_data)} vs {len(eng_data)}).")
    else:
        print("FAIL: One or both directors see no data.")

if __name__ == "__main__":
    verify()
