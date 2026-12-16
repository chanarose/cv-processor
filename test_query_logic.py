#!/usr/bin/env python3
"""Test Query Logic with Hebrew questions"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.query_logic import QueryLogic

SHAI_CV = """
Shai Fertig
0523307590 | 732-934-1401 | shaulfertig@gmail.com | LinkedIn

PROFESSIONAL SUMMARY
Results-driven Healthcare Recruiter and Business Development Professional with over three years of experience in full-cycle
recruiting, candidate sourcing, and client management. Proven ability to lead and train recruiting teams, build candidate pipelines
through traditional and AI-powered sourcing methods, and close placements across many U.S. healthcare facilities.

CORE COMPETENCIES
Full-Cycle Recruitment & Talent Acquisition
AI-Powered CRM Systems & Automation
Team Leadership & Recruiter Training
LinkedIn Recruiter / Sales Navigator / Indeed
Healthcare Staffing (RNs, NPs, DONs, MDS, etc.)
Business Development & Client Relations
Negotiation & Contract Coordination

PROFESSIONAL EXPERIENCE
Director of Healthcare Recruiting | RAM Healthcare Recruiting | 2022 - Present
Recruit top healthcare professionals including Nurse Practitioners, RNs, DONs, and MDS Coordinators for skilled nursing facilities
across the United States.
Manage the full recruitment lifecycle: sourcing, screening, coordinating interviews, negotiating offers, and onboarding placements.
Utilize LinkedIn, Sales Navigator, Indeed, data mining, scraping tools, and AI-CRM systems to identify and engage qualified
candidates.
Train and supervise new recruiters, improving performance and consistency across the team.
Maintain relationships with facility administrators and HR directors, ensuring repeat business.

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
print("QUERY LOGIC TEST - Hebrew & English Questions")
print("="*80)

# Clean old store first
import shutil
import os
if os.path.exists("cv_store"):
    shutil.rmtree("cv_store")

# Initialize
print("\n[1] Loading CV...")
vector_store = VectorStore()

vector_store.add_cv(SHAI_CV)
print(f"    Indexed {len(vector_store.chunks)} chunks\n")

# Create query logic
query_logic = QueryLogic(vector_store)

# Test questions
questions = [
    "האם המועמד הכשיר עובדים חדשים?",  # Did candidate train new workers?
    "What is Shai's most recent position?",
    "כמה שנות ניסיון בגיוס עובדים?",  # How many years recruiting experience?
]

print("[2] Testing Questions\n")

for i, q in enumerate(questions, 1):
    print(f"Q{i}: {q}")
    result = query_logic.answer(q)
    print(f"A: {result['answer'][:200]}...")
    print(f"   Confidence: {result['confidence']:.2%}")
    print(f"   Sources used: {len(result['sources'])}\n")

print("="*80)
print("MODIFIED/CREATED FILES")
print("="*80)
print("- src/rag/multilingual_embedder.py (NEW)")
print("- src/rag/vector_store.py (MODIFIED)")
print("  * Now uses MultilingualEmbedder (intfloat/multilingual-e5-small)")
print("  * Improved section extraction (PROFESSIONAL EXPERIENCE, etc.)")
print("  * Uses IndexFlatIP for cosine similarity")
print("  * Default k=4 for retrieval")
print("- src/rag/query_logic.py (NEW)")
print("  * Simple QueryLogic class")
print("  * Accepts Hebrew or English questions")
print("  * Returns grounded answers with sources")
print("  * Auto-detects language")
