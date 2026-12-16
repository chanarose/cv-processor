#!/usr/bin/env python3
"""Test multilingual embeddings with Hebrew query on English CV"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore

SHAI_CV = """
Shai Fertig
0523307590 | 732-934-1401 | shaulfertig@gmail.com | LinkedIn

PROFESSIONAL SUMMARY
Results-driven Healthcare Recruiter and Business Development Professional with over three years of experience.

CORE COMPETENCIES
Full-Cycle Recruitment, AI-Powered CRM Systems & Automation, Team Leadership, LinkedIn Recruiter / Sales Navigator,
Healthcare Staffing (RNs, NPs, DONs, MDS), Business Development & Client Relations, Negotiation, Strategic Planning

PROFESSIONAL EXPERIENCE
Director of Healthcare Recruiting | RAM Healthcare Recruiting | 2022 - Present
Recruit top healthcare professionals including Nurse Practitioners, RNs, DONs, and MDS Coordinators for skilled nursing facilities.
Manage the full recruitment lifecycle: sourcing, screening, coordinating interviews, negotiating offers, and onboarding placements.
Utilize LinkedIn, Sales Navigator, Indeed, data mining, scraping tools, and AI-CRM systems to identify and engage candidates.
Train and supervise new recruiters, improving performance and consistency across the team.
Maintain relationships with facility administrators and HR directors, ensuring repeat business.

Account Manager | Tzur Investing Firm | 2020 - 2022
Managed investor accounts and built relationships with private investors for real estate projects.

Project Manager | BGU Real Estate | 2018 - 2020
Oversaw property acquisition, renovation, and management for multi-unit rentals.

EDUCATION
MBA - Bar-Ilan University - International Master's in Business Administration
AARTS - Yeshiva Torah College (Miami) - Bachelor's in Talmudic Law

SKILLS
Microsoft Office Suite, Communication, Cold Calling, CRM Management, Strategic Planning, Full Sales Cycle,
Leadership, Financial Analysis, Outreach Campaigns, Negotiation, English & Hebrew (Native), AI Sales Tools
"""

print("="*80)
print("MULTILINGUAL EMBEDDINGS TEST")
print("Testing Hebrew queries on English CV")
print("="*80)

print("\n[1] Loading Shai's CV into vector store...")
vector_store = VectorStore(use_multilingual=True)
vector_store.add_cv(SHAI_CV)
print(f"    Indexed {len(vector_store.chunks)} chunks")
print(f"    Embedding dimension: {vector_store.embedding_dim}\n")

print("[1a] All chunks in vector store:")
for i, chunk in enumerate(vector_store.chunks):
    print(f"    Chunk {i}: {len(chunk)} chars - {chunk[:60]}...")
print()

# Test Hebrew question
query_hebrew = "האם המועמד הכשיר עובדים חדשים?"  # "Did the candidate train new workers?"
print(f"[2] Hebrew Query: {query_hebrew}\n")

print("    Retrieving up to 4 most relevant chunks...\n")
results = vector_store.search(query_hebrew, k=4)

print(f"    Found {len(results)} relevant chunks:\n")
for i, (chunk, score) in enumerate(results, 1):
    # Show if RAM Healthcare is in this chunk
    is_ram = "RAM Healthcare" in chunk

    print(f"    [{i}] Similarity: {score:.3f} {'[RAM Healthcare found!]' if is_ram else ''}")
    print(f"        {chunk[:120]}...")
    print()

print("="*80)
print("TEST RESULTS")
print("="*80)

# Check if RAM Healthcare Recruiting appears in results
ram_found = any("RAM Healthcare" in chunk for chunk, _ in results)

if ram_found:
    print("SUCCESS: RAM Healthcare Recruiting chunk found in top-4 results!")
    print("         Hebrew query successfully retrieved English document content.")
else:
    print("NOTE: RAM Healthcare Recruiting not in top-4.")
    print("      Checking all chunks for reference...")

    for i, chunk in enumerate(vector_store.chunks):
        if "RAM Healthcare" in chunk:
            query_embedding = vector_store.embedder.embed_query(query_hebrew)
            chunk_embedding = vector_store.embedder.embed_single_passage(chunk.replace("passage: ", ""))
            score = chunk_embedding @ query_embedding
            print(f"      Found in chunk {i}: similarity = {score:.3f}")

print("\n" + "="*80)
print("Modified Files")
print("="*80)
print("- src/rag/multilingual_embedder.py (NEW)")
print("- src/rag/vector_store.py (MODIFIED)")
print("  * Now uses MultilingualEmbedder (intfloat/multilingual-e5-small)")
print("  * Uses IndexFlatIP for cosine similarity")
print("  * Default k=4 for retrieval")
print("  * Supports cross-lingual queries")
