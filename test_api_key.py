import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv('C:\\Users\\chanir\\cv-processor\\.env')
api_key = os.getenv('ANTHROPIC_API_KEY')

if not api_key:
    print("[ERROR] API key not found")
    exit(1)

print(f"[OK] API key loaded: {api_key[:20]}...")

try:
    client = Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-opus-5-5",
        max_tokens=100,
        messages=[{"role": "user", "content": "Say hello briefly"}]
    )
    print("[SUCCESS] API is working!")
    print(f"Response: {response.content[0].text}")
except Exception as e:
    print(f"[ERROR] {str(e)[:300]}")
