#!/usr/bin/env python3
"""
Quick Start - Upload Resume and Ask Questions
Simple interface for CV RAG system
"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.query_logic import QueryLogic


def upload_and_query():
    """Upload a resume and ask questions about it"""

    print("""
╔════════════════════════════════════════════════════════════════╗
║                 CV RAG - UPLOAD & QUERY SYSTEM                 ║
║          Ask questions in Hebrew or English about your CV      ║
╚════════════════════════════════════════════════════════════════╝
    """)

    # Step 1: Get resume path
    print("STEP 1: Upload Resume")
    print("-" * 60)
    resume_path = input("Enter path to resume (PDF/TXT): ").strip()

    try:
        with open(resume_path, 'r', encoding='utf-8') as f:
            cv_text = f.read()
    except:
        print("Error: Could not read file. Try again.")
        return

    # Step 2: Index the CV
    print(f"\nSTEP 2: Indexing Resume...")
    print("-" * 60)

    vector_store = VectorStore()
    vector_store.add_cv(cv_text)

    print(f"✓ Resume indexed successfully!")
    print(f"  - Chunks: {len(vector_store.chunks)}")
    print(f"  - Embedding: multilingual-e5-small (384-dim)")

    # Step 3: Create query interface
    print(f"\nSTEP 3: Ask Questions")
    print("-" * 60)
    print("You can now ask questions about the resume.")
    print("Type 'quit' to exit.\n")

    query_logic = QueryLogic(vector_store)

    while True:
        question = input("Question (Hebrew or English): ").strip()

        if question.lower() in ['quit', 'exit', 'q']:
            print("Thank you! Goodbye.")
            break

        if not question:
            continue

        print(f"\nSearching...\n")
        result = query_logic.answer(question)

        print(f"Answer:")
        print(f"{result['answer']}\n")

        print(f"Confidence: {result['confidence']:.1%}")
        print(f"Sources: {len(result['sources'])} chunks")

        if result['sources']:
            print("\nTop source:")
            print(f"  Score: {result['sources'][0]['score']:.3f}")
            print(f"  {result['sources'][0]['text'][:100]}...\n")

        print("-" * 60 + "\n")


if __name__ == "__main__":
    upload_and_query()
