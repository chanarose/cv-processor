#!/usr/bin/env python3
"""
Explanation: When Vector Embedding vs JSON data storage

Flow:
1. CV Upload → Parse → Chunk → EMBED → Save (FAISS + JSON)
2. Query → EMBED question → Search FAISS → Retrieve JSON chunks → Answer
"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.query_logic import QueryLogic
import json

SAMPLE_CV = """
Sarah Johnson
sarah@techmail.com | (555) 987-6543

PROFESSIONAL EXPERIENCE
Senior Data Scientist | AI Corp | 2022 - Present
- Built machine learning pipelines in Python
- Deployed models using TensorFlow and PyTorch
- Improved model accuracy by 35%

Data Analyst | DataSystems | 2020 - 2022
- Analyzed 10M+ records using SQL and Pandas
- Created dashboards in Tableau

EDUCATION
Master of Science | Computer Science | Tech University | 2020

SKILLS
Python, SQL, TensorFlow, PyTorch, Pandas, Tableau, AWS
"""


def show_flow():
    print("╔" + "=" * 68 + "╗")
    print("║" + " VECTOR EMBEDDING FLOW EXPLANATION ".center(68) + "║")
    print("╚" + "=" * 68 + "╝\n")

    # ============================================================
    # STAGE 1: CV UPLOAD & EMBEDDING
    # ============================================================
    print("┌─ STAGE 1: CV UPLOAD & EMBEDDING ─────────────────────────────────┐")
    print("│                                                                   │")
    print("│  INPUT: Raw CV Text (English)                                   │")
    print("│  ↓                                                               │")
    print("│  PROCESS:                                                        │")
    print("│    1. Parse text                                                 │")
    print("│    2. Split into chunks (paragraph-based)                       │")
    print("│    3. ADD PREFIX: 'passage: ' + chunk text                      │")
    print("│    4. SEND TO EMBEDDING MODEL                                   │")
    print("│       └─ Model: multilingual-e5-small (384-dimensional)        │")
    print("│       └─ Output: Vector for each chunk                          │")
    print("│    5. STORE IN TWO PLACES:                                      │")
    print("│       ├─ FAISS (index.faiss) ← 384-dim vectors                  │")
    print("│       └─ JSON (chunks.json) ← Original text                     │")
    print("│                                                                   │")
    print("└─────────────────────────────────────────────────────────────────┘\n")

    # Initialize vector store (this triggers embedding)
    print("🔧 Initializing VectorStore...\n")
    vector_store = VectorStore()

    print("📤 Adding CV (triggers EMBEDDING):\n")
    vector_store.add_cv(SAMPLE_CV)

    print(f"✓ CV processed!")
    print(f"  - Total chunks: {len(vector_store.chunks)}")
    print(f"  - Embeddings created: {len(vector_store.chunks)}")
    print(f"  - Storage locations:")
    print(f"    └─ cv_store/index.faiss (vectors)")
    print(f"    └─ cv_store/chunks.json (original text)\n")

    # ============================================================
    # STAGE 2: QUERY & RETRIEVAL
    # ============================================================
    print("┌─ STAGE 2: QUERY & RETRIEVAL ─────────────────────────────────────┐")
    print("│                                                                   │")
    print("│  INPUT: Question (can be Hebrew or English)                     │")
    print("│  ↓                                                               │")
    print("│  PROCESS:                                                        │")
    print("│    1. Question received in Hebrew or English                     │")
    print("│    2. ADD PREFIX: 'query: ' + question                         │")
    print("│    3. SEND TO EMBEDDING MODEL (SAME MODEL AS CV)               │")
    print("│       └─ Output: 384-dimensional vector                         │")
    print("│    4. SEARCH IN FAISS with cosine similarity                    │")
    print("│       └─ Find similar chunk vectors                             │")
    print("│    5. RETRIEVE CHUNKS FROM JSON                                 │")
    print("│       └─ Get original text using chunk IDs                      │")
    print("│    6. ANSWER with Claude Opus 5.5                               │")
    print("│                                                                   │")
    print("└─────────────────────────────────────────────────────────────────┘\n")

    query_logic = QueryLogic(vector_store)

    questions = [
        "What are Sarah's main skills?",
        "כמה שנות ניסיון?",  # Hebrew: How many years of experience?
        "Did Sarah work at DataSystems?",
    ]

    for i, question in enumerate(questions, 1):
        print(f"🔍 QUERY {i}: \"{question}\"")
        print("   ↓")

        # This triggers embedding of the question
        result = query_logic.answer(question)

        print(f"   ✓ Question embedded (384-dim vector)")
        print(f"   ✓ Searched FAISS for similar vectors")
        print(f"   ✓ Retrieved {len(result['sources'])} chunk(s) from JSON")
        print(f"   ✓ Generated answer\n")
        print(f"   📌 Answer: {result['answer']}\n")

    # ============================================================
    # STAGE 3: DATA STORAGE BREAKDOWN
    # ============================================================
    print("┌─ STAGE 3: WHERE DATA IS STORED ──────────────────────────────────┐")
    print("│                                                                   │")
    print("│  FAISS (index.faiss):                                            │")
    print("│    - Type: Binary vector index                                   │")
    print("│    - Content: 384-dimensional vectors (ONLY NUMBERS)            │")
    print("│    - Used for: Fast similarity search                            │")
    print("│    - Size: Small (~few KB for small CVs)                         │")
    print("│                                                                   │")
    print("│  JSON (chunks.json):                                             │")
    print("│    - Type: Text data                                             │")
    print("│    - Content: Original chunk text                                │")
    print("│    - Used for: Retrieving actual content to show users          │")
    print("│    - Size: Same as original CV text                              │")
    print("│                                                                   │")
    print("│  When query comes:                                               │")
    print("│    1. Question → EMBED → 384-dim vector                         │")
    print("│    2. Vector → Search in FAISS → Get chunk IDs                  │")
    print("│    3. Chunk IDs → Lookup in JSON → Get text                     │")
    print("│    4. Text → Send to Claude → Get answer                        │")
    print("│                                                                   │")
    print("└─────────────────────────────────────────────────────────────────┘\n")

    # Show actual JSON structure
    print("📁 Actual JSON Structure (chunks.json):\n")
    try:
        with open("cv_store/chunks.json", "r", encoding="utf-8") as f:
            chunks = json.load(f)
            print(json.dumps(chunks, indent=2, ensure_ascii=False)[:500] + "...\n")
    except FileNotFoundError:
        print("(chunks.json would look like above)\n")

    # ============================================================
    # SUMMARY TABLE
    # ============================================================
    print("┌─ QUICK REFERENCE TABLE ───────────────────────────────────────────┐")
    print("│                                                                   │")
    print("│  When → EMBEDDING is used:                                       │")
    print("│    ✓ Upload CV                                                   │")
    print("│    ✓ Ask question (Hebrew or English)                            │")
    print("│    ✓ Search similar chunks                                       │")
    print("│                                                                   │")
    print("│  When → JSON is used (NO embedding):                             │")
    print("│    ✓ Retrieve chunk text (after FAISS search)                    │")
    print("│    ✓ Show source chunks to user                                  │")
    print("│    ✓ Store original CV text                                      │")
    print("│                                                                   │")
    print("└─────────────────────────────────────────────────────────────────┘\n")


if __name__ == "__main__":
    show_flow()
