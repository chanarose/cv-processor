import sys
sys.path.insert(0, 'src')
import os
from dotenv import load_dotenv

load_dotenv('.env')

from agent.extraction_agent import extract_cv_data

# Your CV text
cv_text = '''
CHANA ROSENBLUM
Data Scientist | Bioinformatician | Generative AI
+972-503919150 | chanirose2@gmail.com | github.com/chanarose

EDUCATION
Bar-Ilan University
M.Sc. in Computer Science, specialization in Data Science and Artificial Intelligence
2023-2026

Jerusalem College of Technology
B.Sc. in Computer Science
2017-2020

Jerusalem College of Technology
Diploma in Biotechnology
2017-2019

SKILLS
Programming: Python, Java, C++, C, SQL, MySQL, Prolog
ML & AI: Generative AI, RAG, AI Agents, Prompt Engineering, Machine Learning, Deep Learning, Computer Vision
Frameworks: PyTorch, TensorFlow, Scikit-learn, NumPy, pandas, OpenCV, Spark, Matplotlib
Tools: AWS, Power BI, ERP Systems, IntelliJ IDEA, Eclipse, MATLAB

LANGUAGES
English, Hebrew

SUMMARY
Data Scientist and Bioinformatician with experience in generative AI, biomedical data analysis, and software development.

EXPERIENCE
Data Scientist
Taliaz Health | 2026-current
Designed and built an AI-powered WhatsApp support system, automating patient inquiries and reducing administrative workload.
Developed LLM/RAG pipelines, intent classification, prompt engineering, retrieval systems, and AI evaluation frameworks.

Data Scientist / Bioinformatician
Weizmann Institute of Science - GeneCards Suite | 2022-2026
Leading development of GeneChat, a multilingual LLM-based chatbot that improves natural-language access to biomedical knowledge.
Analyze molecular and genomic datasets for integration into biomedical databases and research tools.
Identify knowledge gaps and search limitations while exploring AI-driven methods to improve retrieval and researcher outcomes.

Software Solutions Developer
Pepperi Inc., Ra'anana, Israel | 2021-2022
Implemented software solutions to support business and operational needs.
Enhanced IT systems and resolved technical issues across enterprise environments.
Worked primarily with ERP systems, SQL, and AWS-based solutions.

Freelance AI Agent Developer
Self-Employed | Freelance Project
Built and implemented multiple AI agents for a platform used by established organizations, including law and accounting firms, to automate workflows and support specialized business processes.

SELECTED PROJECTS
GPT Logic Rule Comprehension: Explored how large language models interpret and apply logical rules using prompt engineering and few-shot learning.
RNA Binding Intensities Prediction: Built a deep learning model for predicting RNA-protein binding intensities; ranked 4th out of 15 project groups.
Big Web Data Management: Built a web crawler, evaluated data quality, linked websites, and computed PageRank scores to analyze web connectivity.
Computer Vision Project: Developed a font recognition system using computer vision techniques for image classification, object detection, and tracking.
'''

print("[TEST] Testing extraction with your CV...\n")
print("=" * 60)

result = extract_cv_data(cv_text)

if result.success:
    print("[SUCCESS] EXTRACTION WORKS!\n")
    print("EXTRACTED DATA:")
    print("=" * 60)
    print(f"Name: {result.data.first_name} {result.data.last_name}")
    print(f"Email: {result.data.email or 'Not found'}")
    print(f"Phone: {result.data.phone or 'Not found'}")
    print(f"\nSkills ({len(result.data.skills)}):")
    for skill in result.data.skills[:15]:
        print(f"  - {skill.name}" + (f" ({skill.proficiency})" if skill.proficiency else ""))
    if len(result.data.skills) > 15:
        print(f"  ... and {len(result.data.skills) - 15} more")
    print("\n[OK] YOUR MODEL IS WORKING PERFECTLY!")
    print("\nThe API and extraction are ready.")
    print("Next: Open dashboard.html and upload your CV file there.")
else:
    print("[ERROR] Extraction failed:")
    for error in result.errors:
        print(f"  - {error}")
