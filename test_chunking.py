"""Test chunking approach with specific question"""

from src.rag.vector_store import VectorStore
from src.rag.query_engine import CVQueryEngine

# Sample CV with clear dates/positions
sample_cv = """
JOHN DOE
john@example.com | +1-555-123-4567

PROFESSIONAL EXPERIENCE

Senior Software Engineer
TechCorp Inc. (January 2020 - December 2023)
- Led development of Python microservices
- Managed team of 5 engineers
- Improved system latency by 40%

Software Engineer
StartupXYZ LLC (June 2018 - May 2020)
- Built REST APIs using FastAPI
- Optimized database queries
- Reduced load times by 50%

Junior Developer
ABC Corporation (July 2016 - May 2018)
- Wrote Python scripts
- Maintained legacy systems
- Participated in code reviews

SKILLS

Languages: Python, JavaScript, Go, Java
Frameworks: Django, FastAPI, React, Vue
Databases: PostgreSQL, MongoDB, Redis
Cloud: AWS, Azure, GCP
DevOps: Docker, Kubernetes, CI/CD
"""

def test_chunking():
    """Test: Can we find dates and calculate experience?"""

    print("=" * 70)
    print("TEST: Chunking and Date Retrieval")
    print("=" * 70)

    # Create vector store
    vs = VectorStore(store_path="test_cv_store")
    vs.add_cv(sample_cv, cv_id="test_1")

    print(f"\n✅ Vector store created")
    print(f"   Total chunks: {len(vs.chunks)}")

    # Show what was chunked
    print("\n📋 Chunks created:")
    for i, chunk in enumerate(vs.chunks, 1):
        lines = chunk.split('\n')
        section = lines[0] if lines else "Unknown"
        preview = '\n'.join(lines[:3])
        print(f"\n   Chunk {i}: {section}")
        print(f"   Preview: {preview[:100]}...")
        print(f"   Full length: {len(chunk)} chars")

    # Create query engine
    engine = CVQueryEngine(vs)

    # Test Question: How many years of experience?
    print("\n" + "=" * 70)
    print("QUESTION: How many years of professional experience?")
    print("=" * 70)

    result = engine.answer_question("How many years of professional experience does the candidate have?", top_k=7)

    print("\n📊 TOP-K CHUNKS RETRIEVED:")
    for i, (source, score) in enumerate(result["sources"], 1):
        print(f"\n   [{i}] Confidence: {score:.0%}")
        print(f"       {source[:150]}...")

    print("\n💬 ANSWER FROM CLAUDE:")
    print(f"\n   {result['answer']}")

    # Analysis
    print("\n" + "=" * 70)
    print("ANALYSIS:")
    print("=" * 70)

    # Check what dates were found
    dates_found = []
    for source, score in result["sources"]:
        if any(year in source for year in ["2020", "2021", "2022", "2023", "2018", "2019", "2016", "2017"]):
            dates_found.append(source)

    print(f"\n✅ Dates found in chunks: {len(dates_found)}")
    for i, source in enumerate(dates_found, 1):
        print(f"   [{i}] {source[:80]}...")

    if len(dates_found) >= 3:
        print("\n✅ SUCCESS: Dates were preserved in chunks!")
        print("   → Can calculate experience accurately")
    else:
        print("\n⚠️ WARNING: Some dates might be missing")
        print("   → Might need to adjust chunking strategy")

    return result

if __name__ == "__main__":
    test_chunking()
