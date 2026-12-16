import sys
sys.path.insert(0, 'src')
import os
from dotenv import load_dotenv

# Load .env
load_dotenv('.env')

# Check if key is loaded
api_key = os.getenv('ANTHROPIC_API_KEY')
if api_key:
    print("[OK] ANTHROPIC_API_KEY loaded from .env")
else:
    print("[ERROR] API key not found")
    exit(1)

from agent.extraction_agent import extract_cv_data

cv_text = '''
CHANA ROSENBLUM
Data Scientist | Bioinformatician | Generative AI
+972-503919150 | chanirose2@gmail.com

EDUCATION
Bar-Ilan University - M.Sc. in Computer Science (2023-2026)
Jerusalem College of Technology - B.Sc. in Computer Science (2017-2020)

SKILLS
Programming: Python, Java, C++, C, SQL
ML & AI: Generative AI, RAG, AI Agents, Machine Learning
Frameworks: PyTorch, TensorFlow, Scikit-learn, pandas

EXPERIENCE
Data Scientist - Taliaz Health (2026-current)
Designed AI-powered WhatsApp support system

Data Scientist - Weizmann Institute (2022-2026)
Leading GeneChat development

Software Solutions Developer - Pepperi Inc. (2021-2022)
Implemented software solutions
'''

print("\n[TEST] Testing model...\n")
result = extract_cv_data(cv_text)

if result.success:
    print("[SUCCESS] EXTRACTION WORKS!\n")
    print("=" * 60)
    print("EXTRACTED DATA:")
    print("=" * 60)
    print(f"Name: {result.data.first_name} {result.data.last_name}")
    print(f"Email: {result.data.email or 'Not found'}")
    print(f"Phone: {result.data.phone or 'Not found'}")
    print(f"\nSkills ({len(result.data.skills)}):")
    for skill in result.data.skills[:10]:
        print(f"  - {skill.name}")
    print("\n[OK] MODEL IS WORKING PERFECTLY!")
else:
    print("[ERROR] Failed:")
    for error in result.errors:
        print(f"  - {error}")
