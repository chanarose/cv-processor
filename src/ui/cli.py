import sys
import json
from pathlib import Path
from document_loader import load_cv
from extraction_agent import extract_cv_data
from vector_store import VectorStore
from query_engine import CVQueryEngine

def main():
    print("=" * 60)
    print("CV Processing System with AI Agent")
    print("=" * 60)

    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python main.py <cv_file>              # Extract CV data")
        print("  python main.py --query                 # Query the CV")
        print("\nExample:")
        print("  python main.py resume.pdf")
        print("  python main.py resume.docx")
        sys.exit(1)

    if sys.argv[1] == "--query":
        query_mode(sys.argv[2:] if len(sys.argv) > 2 else [])
    else:
        extract_mode(sys.argv[1])

def extract_mode(cv_file):
    """Question 1: Extract structured data from CV."""
    print(f"\n📄 Loading CV from: {cv_file}")

    try:
        cv_text = load_cv(cv_file)
        print(f"✓ CV loaded successfully ({len(cv_text)} characters)")
    except Exception as e:
        print(f"✗ Error loading CV: {e}")
        sys.exit(1)

    print("\n🤖 Extracting CV data with AI Agent...")
    result = extract_cv_data(cv_text)

    if result.success and result.data:
        print("✓ Extraction successful!\n")
        cv_data = result.data

        output = {
            "first_name": cv_data.first_name,
            "last_name": cv_data.last_name,
            "email": cv_data.email,
            "phone": cv_data.phone,
            "skills": [{"name": s.name, "proficiency": s.proficiency} for s in cv_data.skills]
        }

        print("Extracted Data:")
        print("-" * 40)
        print(f"Name: {cv_data.first_name} {cv_data.last_name}")
        print(f"Email: {cv_data.email if cv_data.email else '❌ Not found'}")
        print(f"Phone: {cv_data.phone if cv_data.phone else '❌ Not found'}")
        print(f"Skills: {len(cv_data.skills)}")
        if cv_data.skills:
            for skill in cv_data.skills:
                proficiency = f" ({skill.proficiency})" if skill.proficiency else ""
                print(f"  - {skill.name}{proficiency}")
        else:
            print("  ❌ No skills found")
        print("-" * 40)

        output_file = Path(cv_file).stem + "_extracted.json"
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2)

        print(f"\n✓ Data saved to: {output_file}")

        create_vector_store(cv_text)

        print("\n💡 Inspect vector store data:")
        print("   python inspect_vector_store.py")
    else:
        print("✗ Extraction failed!")
        for error in result.errors:
            print(f"  - {error}")

def create_vector_store(cv_text):
    """Create vector store for RAG."""
    print("\n🔍 Creating vector store for RAG queries...")

    vs = VectorStore(store_path="cv_store")
    vs.add_cv(cv_text, cv_id="cv_1")

    print("✓ Vector store created!")
    print("💡 Use 'python main.py --query' to ask questions about the CV")

def query_mode(args):
    """Question 2: Query the CV using RAG."""
    print("\n🔄 Loading vector store...")

    vs = VectorStore(store_path="cv_store")
    try:
        vs.load_store()
        if vs.index is None:
            print("✗ No vector store found. Please extract a CV first:")
            print("   python main.py <cv_file>")
            sys.exit(1)
    except Exception as e:
        print(f"✗ Error loading vector store: {e}")
        sys.exit(1)

    print("✓ Vector store loaded!\n")

    engine = CVQueryEngine(vs)

    print("CV Query Engine")
    print("-" * 40)
    print("Ask questions about the CV (type 'exit' to quit)")
    print("Examples:")
    print("  - How many years of experience does the candidate have?")
    print("  - What technologies has the candidate worked with?")
    print("  - Did the candidate work for security companies?")
    print("-" * 40 + "\n")

    while True:
        try:
            question = input("Question: ").strip()

            if question.lower() in ['exit', 'quit', 'q']:
                print("\nGoodbye!")
                break

            if not question:
                continue

            print("\n🤔 Searching CV and generating answer...\n")
            result = engine.answer_question(question)

            print("Answer:")
            print("-" * 40)
            print(result["answer"])
            print("-" * 40)

            if result["sources"]:
                print("\nSources:")
                for i, (source, score) in enumerate(result["sources"], 1):
                    print(f"  [{i}] (confidence: {score:.2f}) {source}")

            print()

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"✗ Error: {e}\n")

if __name__ == "__main__":
    main()
