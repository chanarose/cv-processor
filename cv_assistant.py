#!/usr/bin/env python3
"""
CV Assistant - Main Interface
Hebrew greeting, English CV upload and Q&A
"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.query_logic import QueryLogic
from agent.extraction_agent import extract_cv_data


def main():
    """Main CV Assistant Interface"""

    # Hebrew greeting
    print("""
╔════════════════════════════════════════════════════════════════╗
║                           היי! 👋                              ║
║                    ברוכה הבאה ל-CV Assistant                   ║
╚════════════════════════════════════════════════════════════════╝
    """)

    # English instructions
    print("""
╔════════════════════════════════════════════════════════════════╗
║                     CV ASSISTANT - MAIN MENU                   ║
╚════════════════════════════════════════════════════════════════╝
    """)

    # Step 1: Get CV
    print("\n📄 STEP 1: Upload Resume")
    print("-" * 60)
    print("Please provide your resume/CV in English.\n")

    print("Options:")
    print("  1. Paste resume text directly")
    print("  2. Load from file (txt or pdf)\n")

    choice = input("Enter choice (1 or 2): ").strip()

    cv_text = None

    if choice == "1":
        print("\nPaste your resume (press Enter twice when done):\n")
        lines = []
        empty_count = 0
        while empty_count < 2:
            line = input()
            if line == "":
                empty_count += 1
            else:
                empty_count = 0
                lines.append(line)
        cv_text = "\n".join(lines)

    elif choice == "2":
        filepath = input("Enter file path (txt or pdf): ").strip()
        try:
            if filepath.lower().endswith('.pdf'):
                # Extract text from PDF
                try:
                    from PyPDF2 import PdfReader
                except ImportError:
                    print("Installing PyPDF2...")
                    import subprocess
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "PyPDF2", "-q"])
                    from PyPDF2 import PdfReader

                reader = PdfReader(filepath)
                cv_text = ""
                for page in reader.pages:
                    cv_text += page.extract_text() + "\n"
            else:
                # Read as text file
                with open(filepath, 'r', encoding='utf-8') as f:
                    cv_text = f.read()
        except Exception as e:
            print(f"Error: Could not read file: {e}")
            return

    else:
        print("Invalid choice. Exiting.")
        return

    if not cv_text or len(cv_text.strip()) < 20:
        print("Error: Resume is empty or too short.")
        return

    # Step 2: Extract & Index CV
    print("\n" + "="*60)
    print("📊 STEP 2: Processing Resume")
    print("="*60)

    try:
        # Extract structured data
        print("🔍 Extracting structured data...")
        extraction_result = extract_cv_data(cv_text)
        extracted_data = extraction_result.data.model_dump() if extraction_result.success else None

        if extracted_data:
            print(f"✓ Extracted: {extracted_data['first_name']} {extracted_data['last_name']}")
            if extracted_data.get('email'):
                print(f"  Email: {extracted_data['email']}")
            if extracted_data.get('phone'):
                print(f"  Phone: {extracted_data['phone']}")
            if extracted_data.get('skills'):
                print(f"  Skills: {len(extracted_data['skills'])} found")

        # Index CV for RAG
        print("\n📑 Indexing for semantic search...")
        vector_store = VectorStore()
        vector_store.add_cv(cv_text)
        print(f"✓ Resume indexed successfully!")
        print(f"  - Total chunks: {len(vector_store.chunks)}")
        print(f"  - Embedding model: multilingual-e5-small")
        print(f"  - Hybrid retrieval: Extracted data + Semantic search")
    except Exception as e:
        print(f"Error: Failed to process CV: {e}")
        return

    # Step 3: Q&A Loop
    print("\n" + "="*60)
    print("💬 STEP 3: Ask Questions (Hybrid Retrieval)")
    print("="*60)

    query_logic = QueryLogic(vector_store, extracted_data)

    print("\nYou can now ask questions about the resume.")
    print("Type 'quit' or 'exit' to end.\n")

    while True:
        question = input("What would you like to know? > ").strip()

        if question.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Thank you for using CV Assistant. Goodbye!")
            break

        if not question:
            print("Please enter a question.\n")
            continue

        print("\n🔍 Searching CV...\n")

        try:
            result = query_logic.answer(question)
            print(result['answer'])
            print()

        except Exception as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()
