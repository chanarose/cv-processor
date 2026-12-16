"""
Debug Query Engine - Full transparency into RAG pipeline
Shows every step, score, decision, hallucination detection, etc.
Includes Smart Threshold analysis and Hybrid Search (BM25 + Vector)
"""

from rag.query_engine import CVQueryEngine
from utils.debug_logger import PipelineTracer
from rag.smart_threshold import SmartThreshold
from rag.hybrid_retriever import HybridRetriever

class DebugCVQueryEngine(CVQueryEngine):
    """
    Extended query engine with comprehensive logging.
    Use this to understand exactly what's happening.
    """

    def __init__(self, vector_store, debug=True):
        super().__init__(vector_store)
        self.tracer = PipelineTracer(debug=debug)

    def answer_question_with_full_debug(self, question: str, top_k: int = None) -> dict:
        """
        Answer question with FULL debug output.
        Shows every step, score, hallucination check, etc.
        """

        if top_k is None:
            top_k = 10  # Retrieve more for debugging

        print("\n" + "="*80)
        print(f"STARTING RAG PIPELINE FOR: {question}")
        print("="*80)

        # Step 1: Retrieve
        print(f"\n[STEP 1] Retrieving top-{top_k} chunks...")
        relevant_chunks = self.vector_store.search(question, k=top_k)

        self.tracer.trace_retrieval(question, relevant_chunks)

        if not relevant_chunks:
            print("❌ No chunks found!")
            return {"error": "No relevant information found"}

        # Step 1.5: Apply Smart Threshold (Multi-Factor Decision)
        print(f"\n[STEP 1.5] Applying Smart Threshold (Multi-Factor Analysis)...")
        filtered_chunks = []
        threshold_decisions = []

        for rank, (chunk, score) in enumerate(relevant_chunks, 1):
            metadata = {"section": "CV"}  # Can be enhanced with actual section info
            decision = SmartThreshold.decide(
                score=score,
                rank=rank,
                section_match=False,  # Can be enhanced
                chunk_length=len(chunk),
                query_specificity="medium"
            )

            threshold_decisions.append({
                "rank": rank,
                "score": score,
                "decision": decision
            })

            if decision["include"]:
                filtered_chunks.append((chunk, score))
                status = "✓ INCLUDE"
            else:
                status = "✗ EXCLUDE"

            print(f"{status} | Rank {rank} | Score: {score:.2f} | Confidence: {decision['confidence']:.1%}")
            print(f"       Reason: {decision['include_reason']}")

        self.tracer.trace_threshold_decisions(relevant_chunks, threshold_decisions)

        relevant_chunks = filtered_chunks
        print(f"\n📊 Filtered: {len(relevant_chunks)} of {top_k} chunks passed threshold")

        if not relevant_chunks:
            print("⚠️ No chunks passed threshold! Using top-3 regardless...")
            relevant_chunks = [(chunk, score) for chunk, score in self.vector_store.search(question, k=3)]

        # Step 2: Rerank (if enabled)
        print(f"\n[STEP 2] Reranking...")
        if self.use_reranking and rerank_chunks:
            try:
                reranked = rerank_chunks(question, relevant_chunks, top_k=5)
                self.tracer.trace_reranking(relevant_chunks, reranked)
                relevant_chunks = reranked
                print("✓ Reranking applied")
            except Exception as e:
                print(f"⚠️ Reranking failed: {e}")

        # Step 3: Assemble context
        print(f"\n[STEP 3] Assembling context from {len(relevant_chunks)} chunks...")
        context = "\n\n".join([f"[Chunk {i+1}]\n{chunk}"
                               for i, (chunk, _) in enumerate(relevant_chunks)])

        # Step 4: Generate answer
        print(f"\n[STEP 4] Generating answer with Claude Opus...")
        messages = [
            {
                "role": "user",
                "content": f"""Answer this question ONLY using the provided sources:

QUESTION: {question}

SOURCES:
{context}

Provide a direct answer with supporting details."""
            }
        ]

        response = self.client.messages.create(
            model="claude-opus-5-5",
            max_tokens=2048,
            messages=messages
        )

        answer = response.content[0].text if response.content else "No answer"
        self.tracer.trace_generation(question, context, answer)

        # Step 5: Validate
        print(f"\n[STEP 5] Validating answer for hallucinations...")
        source_texts = [chunk[0] for chunk in relevant_chunks]
        hallucination_check = self.hallucination_detector.check_grounding(
            answer, source_texts, question
        )

        self.tracer.trace_validation(answer, hallucination_check)

        # Print hallucination details
        print(f"\n[HALLUCINATION CHECK]")
        print(f"  Grounding: {hallucination_check.get('grounding_percentage')}%")
        print(f"  Has hallucinations: {hallucination_check.get('has_hallucinations')}")
        print(f"  Confidence: {hallucination_check.get('confidence')}%")

        if hallucination_check.get('hallucinated_claims'):
            print(f"  Hallucinated claims:")
            for claim in hallucination_check.get('hallucinated_claims', []):
                print(f"    - {claim.get('claim', 'Unknown')}")

        # Step 6: Quality check
        print(f"\n[STEP 6] Scoring quality...")
        quality = self.judge.judge_answer_quality(question, answer, source_texts)

        # Build response
        result = {
            "question": question,
            "answer": answer,
            "sources": [
                {
                    "rank": i+1,
                    "text": chunk[:150] + "...",
                    "confidence": float(score * 100),
                    "score": float(score)
                }
                for i, (chunk, score) in enumerate(relevant_chunks)
            ],
            "quality_score": quality.get("quality", 70),
            "grounding_percentage": hallucination_check.get("grounding_percentage", 100),
            "has_hallucinations": hallucination_check.get("has_hallucinations", False),
            "hallucinated_claims": hallucination_check.get("hallucinated_claims", []),
            "validation_confidence": hallucination_check.get("confidence", 100),
            "reranked": self.use_reranking
        }

        # Print final summary
        print(f"\n{'='*80}")
        print("FINAL RESULT:")
        print(f"{'='*80}")
        print(f"Quality Score: {result['quality_score']}/100")
        print(f"Grounding: {result['grounding_percentage']}%")
        print(f"Hallucinations: {'YES ⚠️' if result['has_hallucinations'] else 'NO ✓'}")
        print(f"Sources: {len(result['sources'])} chunks")
        print(f"\nAnswer: {answer[:200]}...\n")

        return result

    def answer_question_with_hybrid_search(self, question: str, alpha: float = 0.7, top_k: int = None) -> dict:
        """
        Answer question using Hybrid Search (BM25 + Vector).

        Args:
            question: The question to answer
            alpha: Vector search weight (0-1). 0.7 = 70% vector, 30% BM25
            top_k: Number of results to retrieve

        Returns:
            Same format as full_debug, but with hybrid search
        """

        if top_k is None:
            top_k = 10

        print("\n" + "="*80)
        print(f"HYBRID SEARCH RAG PIPELINE FOR: {question}")
        print(f"Alpha (vector weight): {alpha}")
        print("="*80)

        # Step 1: Vector search
        print(f"\n[STEP 1] Vector Search (Semantic)...")
        vector_results = self.vector_store.search(question, k=top_k)

        if not vector_results:
            print("❌ No results found!")
            return {"error": "No relevant information found"}

        # Step 2: Hybrid retrieval
        print(f"\n[STEP 2] BM25 + Vector Hybrid Search...")
        hybrid_retriever = HybridRetriever(
            chunks=self.vector_store.chunks,
            embeddings=None
        )

        # Combine results
        hybrid_results = hybrid_retriever.hybrid_search(
            query=question,
            vector_scores=vector_results,
            k=top_k,
            alpha=alpha,
            debug=True
        )

        # Convert to tuples (chunk, score)
        relevant_chunks = [(self.vector_store.chunks[idx], score) for idx, score, _ in hybrid_results]

        # Step 3: Apply Smart Threshold
        print(f"\n[STEP 3] Applying Smart Threshold (Multi-Factor Analysis)...")
        filtered_chunks = []
        threshold_decisions = []

        for rank, (chunk, score) in enumerate(relevant_chunks, 1):
            decision = SmartThreshold.decide(
                score=score,
                rank=rank,
                section_match=False,
                chunk_length=len(chunk),
                query_specificity="medium"
            )

            threshold_decisions.append({
                "rank": rank,
                "score": score,
                "decision": decision
            })

            if decision["include"]:
                filtered_chunks.append((chunk, score))
                status = "✓ INCLUDE"
            else:
                status = "✗ EXCLUDE"

            print(f"{status} | Rank {rank} | Score: {score:.2f} | Confidence: {decision['confidence']:.1%}")
            print(f"       Reason: {decision['include_reason']}")

        self.tracer.trace_threshold_decisions(relevant_chunks, threshold_decisions)

        relevant_chunks = filtered_chunks
        print(f"\n📊 Filtered: {len(relevant_chunks)} of {top_k} chunks passed threshold")

        if not relevant_chunks:
            print("⚠️ No chunks passed threshold! Using top-3 regardless...")
            relevant_chunks = [(chunk, score) for chunk, score in self.vector_store.search(question, k=3)]

        # Step 4: Generate answer
        print(f"\n[STEP 4] Generating answer with Claude Opus...")
        context = "\n\n".join([f"[Chunk {i+1}]\n{chunk}"
                               for i, (chunk, _) in enumerate(relevant_chunks)])

        messages = [
            {
                "role": "user",
                "content": f"""Answer this question ONLY using the provided sources:

QUESTION: {question}

SOURCES:
{context}

Provide a direct answer with supporting details."""
            }
        ]

        response = self.client.messages.create(
            model="claude-opus-5-5",
            max_tokens=2048,
            messages=messages
        )

        answer = response.content[0].text if response.content else "No answer"
        self.tracer.trace_generation(question, context, answer)

        # Step 5: Validate
        print(f"\n[STEP 5] Validating answer for hallucinations...")
        source_texts = [chunk for chunk, _ in relevant_chunks]
        hallucination_check = self.hallucination_detector.check_grounding(
            answer, source_texts, question
        )

        self.tracer.trace_validation(answer, hallucination_check)

        print(f"\n[HALLUCINATION CHECK]")
        print(f"  Grounding: {hallucination_check.get('grounding_percentage')}%")
        print(f"  Has hallucinations: {hallucination_check.get('has_hallucinations')}")
        print(f"  Confidence: {hallucination_check.get('confidence')}%")

        # Build response
        result = {
            "question": question,
            "answer": answer,
            "search_method": "hybrid",
            "alpha": alpha,
            "sources": [
                {
                    "rank": i+1,
                    "text": chunk[:150] + "...",
                    "confidence": float(score * 100),
                    "score": float(score)
                }
                for i, (chunk, score) in enumerate(relevant_chunks)
            ],
            "quality_score": self.judge.judge_answer_quality(question, answer, source_texts).get("quality", 70),
            "grounding_percentage": hallucination_check.get("grounding_percentage", 100),
            "has_hallucinations": hallucination_check.get("has_hallucinations", False),
            "hallucinated_claims": hallucination_check.get("hallucinated_claims", []),
            "validation_confidence": hallucination_check.get("confidence", 100)
        }

        # Print summary
        print(f"\n{'='*80}")
        print("HYBRID SEARCH RESULT:")
        print(f"{'='*80}")
        print(f"Search Method: Hybrid (BM25 + Vector, alpha={alpha})")
        print(f"Quality Score: {result['quality_score']}/100")
        print(f"Grounding: {result['grounding_percentage']}%")
        print(f"Hallucinations: {'YES ⚠️' if result['has_hallucinations'] else 'NO ✓'}")
        print(f"Sources: {len(result['sources'])} chunks")
        print(f"\nAnswer: {answer[:200]}...\n")

        return result

# Helper functions for easy debug mode
def answer_with_debug(vector_store, question: str):
    """Quick function to answer with full debug output."""
    engine = DebugCVQueryEngine(vector_store, debug=True)
    return engine.answer_question_with_full_debug(question)

def answer_with_hybrid(vector_store, question: str, alpha: float = 0.7):
    """Quick function to answer with hybrid search."""
    engine = DebugCVQueryEngine(vector_store, debug=True)
    return engine.answer_question_with_hybrid_search(question, alpha=alpha)
