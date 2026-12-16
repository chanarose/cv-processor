import requests
import os

# Find CV file
cv_files = [
    'C:\\Users\\chanir\\.claude\\uploads\\2adce30f-489d-4c9d-82ca-5e74c25de71d\\Chani_Rosenblum_CV_1 (3).pdf',
    'Chani_Rosenblum_CV_1 (3).pdf'
]

cv_file = None
for path in cv_files:
    if os.path.exists(path):
        cv_file = path
        break

if not cv_file:
    print("[ERROR] CV file not found")
    print("Looked for:")
    for path in cv_files:
        print(f"  - {path}")
    exit(1)

print(f"[OK] Found CV file: {cv_file}\n")

# Upload to API
api_url = 'http://localhost:5000/api/upload'
print(f"[TEST] Uploading to {api_url}...\n")

try:
    with open(cv_file, 'rb') as f:
        files = {'file': f}
        response = requests.post(api_url, files=files, timeout=60)

    if response.status_code == 200:
        result = response.json()
        print("[SUCCESS] Upload successful!\n")
        print("=" * 60)
        print("EXTRACTED DATA:")
        print("=" * 60)
        data = result.get('data', {})
        print(f"Name: {data.get('first_name')} {data.get('last_name')}")
        print(f"Email: {data.get('email', 'Not found')}")
        print(f"Phone: {data.get('phone', 'Not found')}")
        print(f"\nSkills ({len(data.get('skills', []))}):")
        for skill in data.get('skills', [])[:10]:
            print(f"  - {skill.get('name')}")
        if len(data.get('skills', [])) > 10:
            print(f"  ... and {len(data.get('skills', [])) - 10} more")
        print("\n[OK] MODEL IS WORKING!")
    else:
        print(f"[ERROR] Status: {response.status_code}")
        print(f"Response: {response.text}")

except Exception as e:
    print(f"[ERROR] {str(e)}")
