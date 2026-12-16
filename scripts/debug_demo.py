"""
Full Debug Demo - See everything that happens
"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.debug_query_engine import DebugCVQueryEngine, answer_with_hybrid
from agent.extraction_agent import extract_cv_data
from utils.debug_logger import PipelineTracer
from rag.smart_threshold import SmartThreshold
from rag.hybrid_retriever import HybridRetriever
import json

# Chana's CV text
CHANA_CV = """
CHANA ROSENBLUM
Data Scientist | Bioinformatician | Generative AI
+972-503919150 | chanirose2@gmail.com | github.com/chanarose

EDUCATION
Bar-Ilan University - M.Sc. in Computer Science (2023-2026)
Jerusalem College of Technology - B.Sc. in Computer Science (2017-2020)
Jerusalem College of Technology - Diploma in Biotechnology (2017-2019)

SKILLS
Programming: Python, Java, C++, C, SQL, MySQL, Prolog
ML & AI: Generative AI, RAG, AI Agents, Prompt Engineering, Machine Learning, Deep Learning, Computer Vision
Frameworks: PyTorch, TensorFlow, Scikit-learn, NumPy, pandas, OpenCV, Spark, Matplotlib
Tools: AWS, Power BI, ERP Systems, IntelliJ IDEA, Eclipse, MATLAB

EXPERIENCE
Data Scientist - Taliaz Health (2026-current)
Designed and built an AI-powered WhatsApp support system
Developed LLM/RAG pipelines, intent classification, prompt engineering

Data Scientist / Bioinformatician - Weizmann Institute (2022-2026)
Leading development of GeneChat, multilingual LLM-based chatbot
Analyzing molecular and genomic datasets

Software Solutions Developer - Pepperi Inc. (2021-2022)
Implemented software solutions, ERP systems, SQL, AWS

PROJECTS
GPT Logic Rule Comprehension - LLM interpretation of logical rules
RNA Binding Intensities Prediction - Deep learning model (ranked 4th)
Big Web Data Management - Web crawler, PageRank analysis
Computer Vision Project - Font recognition system
"""

def demo_extraction():
    """Demo 1: Extraction with logging."""
    print("\n" + "="*80)
    print("DEMO 1: EXTRACTION")
    print("="*80)

    tracer = PipelineTracer(debug=True)

    print(f"\nInput CV length: {len(CHANA_CV)} characters")
    print(f"Input preview: {CHANA_CV[:100]}...\n")

    # Extract
    result = extract_cv_data(CHANA_CV)

    if result.success:
        tracer.trace_extraction(CHANA_CV, {
            "first_name": result.data.first_name,
            "last_name": result.data.last_name,
            "email": result.data.email,
            "phone": result.data.phone,
            "skills": [{"name": s.name, "proficiency": s.proficiency} for s in result.data.skills]
        })

        print("\n✅ EXTRACTION SUCCESSFUL!")
        print(f"Name: {result.data.first_name} {result.data.last_name}")
        print(f"Email: {result.data.email}")
        print(f"Phone: {result.data.phone}")
        print(f"Skills: {len(result.data.skills)} extracted")

        return True
    else:
        print("\n❌ Extraction failed")
        return False

def demo_indexing():
    """Demo 2: Chunking and Embedding with logging."""
    print("\n" + "="*80)
    print("DEMO 2: CHUNKING & EMBEDDING")
    print("="*80)

    tracer = PipelineTracer(debug=True)

    print(f"\nInitializing vector store...")
    vector_store = VectorStore()

    print(f"Adding CV to store...")
    vector_store.add_cv(CHANA_CV)

    # Log chunking
    chunks = vector_store.chunks
    tracer.trace_chunking(chunks, vector_store.metadata)

    print(f"\n✅ INDEXING COMPLETE!")
    print(f"Total chunks: {len(chunks)}")
    print(f"Chunk size range: {min(len(c) for c in chunks)}-{max(len(c) for c in chunks)} chars")

    # Print sample chunks
    print(f"\nSample chunks (first 3):")
    for i, chunk in enumerate(chunks[:3], 1):
        print(f"\n[Chunk {i}]")
        print(f"Length: {len(chunk)} chars")
        print(f"Content: {chunk[:150]}...")

    return vector_store

def demo_threshold_analysis():
    """Demo 2.5: Show Smart Threshold decisions."""
    print("\n" + "="*80)
    print("DEMO 2.5: SMART THRESHOLD ANALYSIS")
    print("="*80)

    # Example scores from retrieval
    test_scores = [
        ("Exact match - job title", 0.94),
        ("Highly relevant - company", 0.82),
        ("Relevant - skills", 0.68),
        ("Marginal - related work", 0.52),
        ("Noise - background", 0.38),
    ]

    print("\n📊 Multi-Factor Threshold Decisions:\n")

    for rank, (text, score) in enumerate(test_scores, 1):
        decision = SmartThreshold.decide(
            score=score,
            rank=rank,
            section_match=(rank <= 2),
            chunk_length=200 + (rank * 50),
            query_specificity="medium"
        )

        status = "✓ INCLUDE" if decision["include"] else "✗ EXCLUDE"
        print(f"{status} | Rank {rank} | Score: {score:.2f} | Confidence: {decision['confidence']:.1%}")
        print(f"       Text: {text}")
        print(f"       Reason: {decision['include_reason']}")
        print()

def demo_hybrid_search(vector_store):
    """Demo 3: Hybrid Search (BM25 + Vector)."""
    print("\n" + "="*80)
    print("DEMO 3: HYBRID SEARCH - BM25 + VECTOR COMBINED")
    print("="*80)

    # Show hybrid strategy guide
    retriever = HybridRetriever(chunks=vector_store.chunks)
    retriever.print_strategy_guide()

    # Test hybrid search with different alpha values
    test_query = "What programming languages and AI tools does Chana use?"

    print(f"\n{'='*80}")
    print(f"TEST QUERY: {test_query}")
    print(f"{'='*80}")

    alphas = [0.3, 0.5, 0.7]  # Different weighting strategies

    for alpha in alphas:
        print(f"\n{'#'*80}")
        print(f"ALPHA = {alpha} ({'BM25-Heavy' if alpha < 0.5 else 'Vector-Heavy' if alpha > 0.5 else 'Balanced'})")
        print(f"{'#'*80}")

        result = answer_with_hybrid(vector_store, test_query, alpha=alpha)

def demo_query(vector_store):
    """Demo 4: Full RAG with detailed logging."""
    print("\n" + "="*80)
    print("DEMO 4: VECTOR SEARCH + SMART THRESHOLD")
    print("="*80)

    # Create debug engine
    engine = DebugCVQueryEngine(vector_store, debug=True)

    # Ask questions
    questions = [
        "What is Chana's most recent job?",
        "What skills does Chana have with AI?",
        "How many years of experience does Chana have?",
    ]

    results = []
    for question in questions:
        print(f"\n{'#'*80}")
        print(f"QUESTION: {question}")
        print(f"{'#'*80}")

        result = engine.answer_question_with_full_debug(question)
        results.append(result)

    return results

def print_hallucination_report(results):
    """Print hallucination analysis."""
    print("\n" + "="*80)
    print("HALLUCINATION ANALYSIS")
    print("="*80)

    for i, result in enumerate(results, 1):
        print(f"\nQuestion {i}: {result['question']}")
        print(f"  Grounding: {result.get('grounding_percentage')}%")
        print(f"  Has hallucinations: {result.get('has_hallucinations')}")
        print(f"  Quality: {result.get('quality_score')}/100")

        if result.get('hallucinated_claims'):
            print(f"  Hallucinated claims:")
            for claim in result['hallucinated_claims']:
                print(f"    - {claim}")

def print_top_5_analysis(results):
    """Print top-5 retrieval analysis."""
    print("\n" + "="*80)
    print("TOP-5 RETRIEVAL SCORES")
    print("="*80)

    for i, result in enumerate(results, 1):
        print(f"\nQuestion {i}: {result['question']}")
        print("Sources (Top 5):")
        for source in result.get('sources', [])[:5]:
            print(f"  [{source['rank']}] Score: {source['score']:.4f} ({source['confidence']:.1f}%)")
            print(f"      {source['text']}")

if __name__ == "__main__":
    print("\n🔍 CV ASSISTANT - FULL DEBUG DEMO")
    print("Shows every step, score, and decision\n")

    # Demo 1: Extraction
    success = demo_extraction()
    if not success:
        sys.exit(1)

    # Demo 2: Indexing
    vector_store = demo_indexing()

    # Demo 2.5: Threshold Analysis
    demo_threshold_analysis()

    # Demo 3: Hybrid Search (BM25 + Vector)
    demo_hybrid_search(vector_store)

    # Demo 4: Full RAG with questions
    results = demo_query(vector_store)

    # Analysis
    print_top_5_analysis(results)
    print_hallucination_report(results)

    # Summary
    print("\n" + "="*80)
    print("✅ DEMO COMPLETE")
    print("="*80)
    print("\nCheck debug_log.json for full details of every step")
