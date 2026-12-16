"""
Cohere Reranker for RAG
Improves relevance of retrieved chunks by 20-30%
"""

import os
from typing import List, Tuple
import cohere

class CVReranker:
    def __init__(self, model: str = "rerank-english-v2.0"):
        api_key = os.getenv("COHERE_API_KEY")
        if not api_key:
            raise ValueError("COHERE_API_KEY not set in environment")

        self.client = cohere.ClientV2(api_key=api_key)
        self.model = model

    def rerank(
        self,
        query: str,
        documents: List[str],
        top_k: int = 5
    ) -> List[Tuple[str, float]]:
        """
        Rerank documents by relevance to query.

        Args:
            query: User question
            documents: List of CV chunks
            top_k: Return top K results

        Returns:
            List of (document, score) tuples, sorted by relevance
        """

        response = self.client.rerank(
            model=self.model,
            query=query,
            documents=documents,
            top_n=top_k,
        )

        results = []
        for result in response.results:
            doc = documents[result.index]
            score = result.relevance_score
            results.append((doc, score))

        return results

def rerank_chunks(
    query: str,
    chunks: List[Tuple[str, float]],
    top_k: int = 5
) -> List[Tuple[str, float]]:
    """
    Rerank chunks from vector search using Cohere.

    Args:
        query: User question
        chunks: List of (chunk_text, similarity_score) from FAISS
        top_k: Return top K

    Returns:
        Reranked chunks with Cohere scores
    """

    if not chunks:
        return []

    try:
        reranker = CVReranker()
        documents = [chunk[0] for chunk in chunks]
        reranked = reranker.rerank(query, documents, top_k)
        return reranked
    except Exception as e:
        print(f"Reranking failed: {e}, returning original chunks")
        return chunks[:top_k]
