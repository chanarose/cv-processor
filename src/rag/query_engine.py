from anthropic import Anthropic
from rag.vector_store import VectorStore
from utils.judge import get_judge
from utils.hallucination_detector import HallucinationDetector
from utils.config import RAG_CONFIG
import sys
import os

# Optional: Import reranker if Cohere API key available
try:
    from rag.reranker import rerank_chunks
    HAS_RERANKER = bool(os.getenv("COHERE_API_KEY"))
except:
    HAS_RERANKER = False
    rerank_chunks = None

client = Anthropic()

class CVQueryEngine:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.judge = get_judge()
        self.hallucination_detector = HallucinationDetector()
        self.use_reranking = RAG_CONFIG.get("rerank_enabled", False) and HAS_RERANKER

    def answer_question(self, question: str, top_k: int = None) -> dict:
        """Answer a question about the CV using RAG with optional reranking."""

        if top_k is None:
            top_k = RAG_CONFIG.get("top_k_retrieve", 10)

        # Step 1: Retrieve chunks
        relevant_chunks = self.vector_store.search(question, k=top_k)

        if not relevant_chunks:
            return {
                "question": question,
                "answer": "No relevant information found in the CV.",
                "sources": [],
                "quality_score": 0
            }

        # Step 2: Rerank if enabled
        if self.use_reranking and rerank_chunks:
            try:
                relevant_chunks = rerank_chunks(
                    question,
                    relevant_chunks,
                    top_k=RAG_CONFIG.get("top_k_final", 5)
                )
            except Exception as e:
                print(f"Reranking failed: {e}, using original chunks")

        # Step 3: Generate answer
        context = "\n\n".join([f"[Chunk {i+1}]\n{chunk}"
                               for i, (chunk, _) in enumerate(relevant_chunks)])

        messages = [
            {
                "role": "user",
                "content": f"""Based on the following CV excerpts, answer this question: "{question}"

CV Excerpts:
{context}

Please provide:
1. A direct, concise answer to the question
2. Key supporting details from the CV
3. Be specific with examples when relevant

If you cannot find relevant information, say so clearly."""
            }
        ]

        response = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=2048,
            messages=messages
        )

        answer = response.content[0].text if response.content else "No answer generated"

        # Step 4: Detect hallucinations
        source_texts = [chunk[0] for chunk in relevant_chunks]
        hallucination_check = self.hallucination_detector.check_grounding(
            answer, source_texts, question
        )

        # Step 5: Judge answer quality
        quality = self.judge.judge_answer_quality(question, answer, source_texts)

        return {
            "question": question,
            "answer": answer,
            "sources": [(chunk[:100] + "..." if len(chunk) > 100 else chunk, score)
                       for chunk, score in relevant_chunks],
            "quality_score": quality.get("quality", 70),
            "is_grounded": quality.get("is_grounded", True),
            "hallucination_check": {
                "has_hallucinations": hallucination_check.get("has_hallucinations", False),
                "grounding_percentage": hallucination_check.get("grounding_percentage", 100),
                "confidence": hallucination_check.get("confidence", 100)
            },
            "reranked": self.use_reranking
        }

    def ask_multiple_questions(self, questions: list) -> list:
        """Answer multiple questions about the CV."""
        results = []
        for question in questions:
            result = self.answer_question(question)
            results.append(result)
        return results
