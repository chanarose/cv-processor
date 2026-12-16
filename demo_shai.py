#!/usr/bin/env python3
"""
Demo - Shai's CV Question Answering
Multilingual E5 Embeddings with Hebrew & English
"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.query_logic import QueryLogic
from agent.extraction_agent import extract_cv_data

# Shai's Resume
SHAI_CV = """
Shai Fertig
0523307590 |732-934-1401 | shaulfertig@gmail.com | LinkedIn

PROFESSIONAL SUMMARY
Results-driven Healthcare Recruiter and Business Development Professional with over three years of experience in full-cycle
recruiting, candidate sourcing, and client management. Proven ability to lead and train recruiting teams, build candidate pipelines
through traditional and AI-powered sourcing methods, and close placements across many U.S. healthcare facilities. Combines strong
interpersonal skills with advanced data-driven strategies to identify, attract, and retain top clinical talent.

CORE COMPETENCIES
Full-Cycle Recruitment & Talent Acquisition
AI-Powered CRM Systems & Automation
Team Leadership & Recruiter Training
LinkedIn Recruiter / Sales Navigator / Indeed
Healthcare Staffing (RNs, NPs, DONs, MDS, etc.)
Business Development & Client Relations
Data Mining & Candidate Sourcing
Negotiation & Contract Coordination
Strategic Planning & Pipeline Management

PROFESSIONAL EXPERIENCE
Director of Healthcare Recruiting | RAM Healthcare Recruiting | 2022 - Present
Recruit top healthcare professionals including Nurse Practitioners, RNs, DONs, and MDS Coordinators for skilled nursing facilities
across the United States.
Manage the full recruitment lifecycle: sourcing, screening, coordinating interviews, negotiating offers, and onboarding placements.
Utilize LinkedIn, Sales Navigator, Indeed, data mining, scraping tools, and AI-CRM systems to identify and engage qualified
candidates.
Train and supervise new recruiters, improving performance and consistency across the team.
Maintain relationships with facility administrators and HR directors, ensuring repeat business.
Collaborate with management to develop recruitment strategies and meet placement goals.

Account Manager | Tzur Investing Firm | 2020 - 2022
Managed investor accounts and built relationships with private investors for real estate projects in Israel and abroad.
Located and followed up with new investor leads through CRM tracking and personalized communication.
Presented investment opportunities, negotiated terms, and coordinated legal and financial documentation.
Developed sales, negotiation, client management, and compliance oversight expertise.

Project Manager | BGU Real Estate | 2018 - 2020
Oversaw property acquisition, renovation, and management for multi-unit rentals.
Managed advertising, contract negotiation, budgeting, and financial reporting.
Coordinated maintenance and tenant relations to ensure positive cash flow and satisfaction.

EDUCATION
MBA - Bar-Ilan University - International Master's in Business Administration
AARTS - Yeshiva Torah College (Miami) - Bachelor's in Talmudic Law

SKILLS
Microsoft Office Suite, Communication, Cold Calling, CRM Management, Strategic Planning, Full Sales Cycle,
Leadership, Financial Analysis, Outreach Campaigns, Negotiation, English & Hebrew (Native), AI Sales Tools
"""

def main():
    print("""
╔════════════════════════════════════════════════════════════════╗
║                           היי! 👋                              ║
║                    ברוכה הבאה ל-CV Assistant                   ║
╚════════════════════════════════════════════════════════════════╝
    """)

    print("📄 Loading Shai's Resume...\n")

    # Index CV
    import shutil
    import os
    if os.path.exists("cv_store"):
        shutil.rmtree("cv_store")

    vector_store = VectorStore()
    vector_store.add_cv(SHAI_CV)

    print(f"✓ Resume loaded successfully!")
    print(f"  Chunks: {len(vector_store.chunks)}")
    print(f"  Model: multilingual-e5-small\n")

    # Extract structured data for hybrid retrieval
    print("🔍 Extracting structured data for direct queries...")
    extraction_result = extract_cv_data(SHAI_CV)
    extracted_data = extraction_result.data.model_dump() if extraction_result.success else None

    if extracted_data:
        print(f"✓ Extracted: {extracted_data['first_name']} {extracted_data['last_name']}")
        print(f"  Email: {extracted_data.get('email', 'N/A')}")
        print(f"  Phone: {extracted_data.get('phone', 'N/A')}")
        print(f"  Skills: {len(extracted_data.get('skills', []))} found\n")

    # Create query interface with hybrid retrieval
    query_logic = QueryLogic(vector_store, extracted_data)

    # Test questions - Hebrew and English
    test_questions = [
        "How many years of experience does Shai have?",
        "כמה שנות ניסיון יש לשי?",
        "What companies did Shai work for?",
        "איזה כישורים יש לשי?",
        "Did Shai train recruiters?",
        "האם שי עבד בתחום הגיוס?",
    ]

    print("="*60)
    print("💬 ASKING QUESTIONS ABOUT SHAI'S CV")
    print("="*60)

    for i, question in enumerate(test_questions, 1):
        print(f"\n[Q{i}] {question}")
        print("-" * 60)

        result = query_logic.answer(question)
        print(f"[A{i}] {result['answer']}\n")

    print("\n" + "="*60)
    print("✓ Demo Complete!")
    print("="*60)

if __name__ == "__main__":
    main()
