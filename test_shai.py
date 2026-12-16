#!/usr/bin/env python3
"""Test RAG system on Shai's CV"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.debug_query_engine import DebugCVQueryEngine

SHAI_CV = """
Shai Fertig
0523307590 | 732-934-1401 | shaulfertig@gmail.com | LinkedIn

PROFESSIONAL SUMMARY
Results-driven Healthcare Recruiter and Business Development Professional with over three years of experience in full-cycle
recruiting, candidate sourcing, and client management. Proven ability to lead and train recruiting teams, build candidate pipelines
through traditional and AI-powered sourcing methods, and close placements across many U.S. healthcare facilities.

CORE COMPETENCIES
Full-Cycle Recruitment, AI-Powered CRM Systems & Automation, Team Leadership, LinkedIn Recruiter / Sales Navigator,
Healthcare Staffing (RNs, NPs, DONs, MDS), Business Development & Client Relations, Negotiation, Strategic Planning

PROFESSIONAL EXPERIENCE
Director of Healthcare Recruiting | RAM Healthcare Recruiting | 2022 - Present
Recruit top healthcare professionals including Nurse Practitioners, RNs, DONs, and MDS Coordinators for skilled nursing facilities.
Manage the full recruitment lifecycle: sourcing, screening, coordinating interviews, negotiating offers, and onboarding placements.
Utilize LinkedIn, Sales Navigator, Indeed, data mining, scraping tools, and AI-CRM systems to identify and engage candidates.
Train and supervise new recruiters, improving performance and consistency across the team.

Account Manager | Tzur Investing Firm | 2020 - 2022
Managed investor accounts and built relationships with private investors for real estate projects in Israel and abroad.
Located and followed up with new investor leads through CRM tracking and personalized communication.
Presented investment opportunities, negotiated terms, and coordinated legal and financial documentation.

Project Manager | BGU Real Estate | 2018 - 2020
Oversaw property acquisition, renovation, and management for multi-unit rentals.
Managed advertising, contract negotiation, budgeting, and financial reporting.

EDUCATION
MBA - Bar-Ilan University - International Master's in Business Administration
AARTS - Yeshiva Torah College (Miami) - Bachelor's in Talmudic Law

SKILLS
Microsoft Office Suite, Communication, Cold Calling, CRM Management, Strategic Planning, Full Sales Cycle,
Leadership, Financial Analysis, Outreach Campaigns, Negotiation, English & Hebrew (Native), AI Sales Tools
"""

print("="*80)
print("SHAI'S CV - RAG SYSTEM TEST")
print("="*80)

print("\n[STEP 1] Indexing Shai's CV...")
vector_store = VectorStore()
vector_store.add_cv(SHAI_CV)
print(f"Indexed {len(vector_store.chunks)} chunks from CV\n")

print("[STEP 2] Testing Q&A with Smart Threshold...\n")

engine = DebugCVQueryEngine(vector_store, debug=False)

questions = [
    "What is Shai's most recent job and company?",
    "What AI tools and CRM systems does Shai use?",
    "How many years of recruiting experience does Shai have?"
]

results = []
for i, q in enumerate(questions, 1):
    print(f"\n{'#'*80}")
    print(f"Q{i}: {q}")
    print(f"{'#'*80}")

    result = engine.answer_question_with_full_debug(q)
    results.append(result)

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

for i, result in enumerate(results, 1):
    print(f"\nQ{i}: {result['question']}")
    if result.get('answer'):
        answer = result['answer'][:250].replace('\n', ' ')
        print(f"A: {answer}...")
        print(f"   Confidence: {result.get('grounding_percentage')}% | Quality: {result.get('quality_score')}/100")
        print(f"   Hallucinations: {'YES' if result.get('has_hallucinations') else 'NO'}")
    else:
        print("   ERROR: No answer")

print("\n" + "="*80)
print("DEMO COMPLETE - Check debug_log.json for full pipeline details")
print("="*80)
