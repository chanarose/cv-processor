import sys
sys.path.insert(0, 'src')
import os
import json
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv('.env')

client = Anthropic()

cv_text = '''CHANA ROSENBLUM
Data Scientist | Bioinformatician | Generative AI
+972-503919150 | chanirose2@gmail.com | github.com/chanarose

EDUCATION
Bar-Ilan University - M.Sc. in Computer Science (2023-2026)
Jerusalem College of Technology - B.Sc. in Computer Science (2017-2020)

SKILLS
Programming: Python, Java, C++, C, SQL, MySQL
ML & AI: Generative AI, RAG, AI Agents, Machine Learning, Deep Learning
Frameworks: PyTorch, TensorFlow, Scikit-learn, pandas, OpenCV

EXPERIENCE
Data Scientist - Taliaz Health (2026-current)
Designed AI-powered WhatsApp support system
Developed LLM/RAG pipelines, intent classification, prompt engineering

Data Scientist - Weizmann Institute (2022-2026)
Leading GeneChat development
Analyzing molecular and genomic datasets

Software Solutions Developer - Pepperi Inc. (2021-2022)
Implemented software solutions
Worked with ERP, SQL, AWS
'''

prompt = f'''Extract information from this CV and return JSON:

{cv_text}

Return ONLY valid JSON (no markdown, no explanation):
{{
    "first_name": "...",
    "last_name": "...",
    "email": "...",
    "phone": "...",
    "skills": [
        {{"name": "...", "proficiency": "..."}},
        ...
    ]
}}
'''

print("[TEST] Extracting CV data...\n")

try:
    response = client.messages.create(
        model="claude-opus-5-5",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    # Handle thinking blocks
    text = ""
    for block in response.content:
        if hasattr(block, 'text'):
            text = block.text
            break

    if not text:
        print(f"[ERROR] No text in response: {response.content}")
        exit(1)

    print(text)

    # Try to parse JSON
    try:
        data = json.loads(text)
        print("\n" + "=" * 60)
        print("[SUCCESS] EXTRACTION WORKS!\n")
        print(f"Name: {data.get('first_name')} {data.get('last_name')}")
        print(f"Email: {data.get('email')}")
        print(f"Phone: {data.get('phone')}")
        print(f"\nSkills ({len(data.get('skills', []))}):")
        for skill in data.get('skills', [])[:10]:
            print(f"  - {skill.get('name')}")
        print("\n[OK] MODEL IS WORKING!")
    except:
        print("\n[Note] Response not valid JSON, but API is responding")

except Exception as e:
    print(f"[ERROR] {str(e)[:300]}")
