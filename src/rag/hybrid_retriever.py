"""
Hybrid Retriever - Combines BM25 (Lexical) + Vector Search (Semantic)
Best of both worlds: keyword precision + semantic understanding
"""

from rank_bm25 import BM25Okapi
from typing import List, Tuple, Dict
import numpy as np


class HybridRetriever:
    """
    Retrieves chunks using both BM25 and Vector Search,
    then intelligently merges and ranks results.
    """

    def __init__(self, chunks: List[str], embeddings: np.ndarray = None):
        """
        Initialize with chunks and embeddings.

        Args:
            chunks: List of text chunks
            embeddings: Optional pre-computed embeddings
        """
        self.chunks = chunks
        self.embeddings = embeddings

        # Tokenize for BM25
        self.tokenized_chunks = [self._tokenize(chunk) for chunk in chunks]
        self.bm25 = BM25Okapi(self.tokenized_chunks)

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Simple tokenization."""
        return text.lower().split()

    def bm25_search(self, query: str, k: int = 10) -> List[Tuple[int, float]]:
        """
        Search using BM25 (lexical/keyword search).

        Args:
            query: Search query
            k: Number of results

        Returns:
            List of (chunk_index, bm25_score)
        """
        query_tokens = self._tokenize(query)
        scores = self.bm25.get_scores(query_tokens)

        # Get top-k indices and scores
        top_indices = np.argsort(scores)[::-1][:k]
        results = [(int(idx), float(scores[idx])) for idx in top_indices]

        return results

    def normalize_scores(self, scores: List[float]) -> List[float]:
        """Normalize scores to 0-1 range."""
        if not scores or max(scores) == 0:
            return scores

        max_score = max(scores)
        min_score = min(scores)

        if max_score == min_score:
            return [1.0] * len(scores)

        return [(s - min_score) / (max_score - min_score) for s in scores]

    def hybrid_search(
        self,
        query: str,
        vector_scores: List[Tuple[int, float]],
        k: int = 10,
        alpha: float = 0.6,
        debug: bool = False
    ) -> List[Tuple[int, float, Dict]]:
        """
        Hybrid search combining BM25 and Vector scores.

        Args:
            query: Search query
            vector_scores: Pre-computed vector search results (index, score)
            k: Number of final results
            alpha: Weight for vector search (0-1). Higher = more vector-biased
                   - 0.5: Equal weight
                   - 0.6: 60% vector, 40% BM25 (recommended)
                   - 0.7: 70% vector, 30% BM25 (more semantic)
            debug: Print debug info

        Returns:
            List of (chunk_index, combined_score, metadata_dict)
        """

        # Get BM25 results
        bm25_results = self.bm25_search(query, k=k * 2)

        # Create score dictionaries
        bm25_dict = {idx: score for idx, score in bm25_results}
        vector_dict = {idx: score for idx, score in vector_scores[:k * 2]}

        # Get union of indices
        all_indices = set(bm25_dict.keys()) | set(vector_dict.keys())

        # Normalize scores
        bm25_scores = list(bm25_dict.values())
        vector_scores_list = list(vector_dict.values())

        bm25_normalized = self.normalize_scores(bm25_scores)
        vector_normalized = self.normalize_scores(vector_scores_list)

        # Map back to normalized dicts
        bm25_norm_dict = {
            idx: bm25_normalized[i] for i, idx in enumerate(bm25_dict.keys())
        }
        vector_norm_dict = {
            idx: vector_normalized[i] for i, idx in enumerate(vector_dict.keys())
        }

        # Combine scores
        combined = []
        for idx in all_indices:
            bm25_score = bm25_norm_dict.get(idx, 0.0)
            vector_score = vector_norm_dict.get(idx, 0.0)

            # Weighted combination
            combined_score = (alpha * vector_score) + ((1 - alpha) * bm25_score)

            # Track sources
            sources = []
            if idx in bm25_dict:
                sources.append(f"BM25({bm25_dict[idx]:.3f})")
            if idx in vector_dict:
                sources.append(f"Vector({vector_dict[idx]:.3f})")

            combined.append(
                (
                    idx,
                    combined_score,
                    {
                        "bm25_score": bm25_score,
                        "vector_score": vector_score,
                        "combined_score": combined_score,
                        "sources": " + ".join(sources),
                    },
                )
            )

        # Sort by combined score
        combined.sort(key=lambda x: x[1], reverse=True)

        if debug:
            print("\n[HYBRID SEARCH DEBUG]")
            print(f"Query: {query}")
            print(f"Alpha (vector weight): {alpha}")
            print(f"BM25 results: {len(bm25_dict)}")
            print(f"Vector results: {len(vector_dict)}")
            print(f"Combined results: {len(combined)}")
            print("\nTop-5 Combined Scores:")
            for i, (idx, score, meta) in enumerate(combined[:5], 1):
                print(
                    f"  [{i}] Score: {score:.3f} | {meta['sources']}"
                )
                print(f"       {self.chunks[idx][:80]}...")

        return combined[:k]

    @staticmethod
    def compare_searches(
        query: str,
        bm25_results: List[Tuple[int, float]],
        vector_results: List[Tuple[int, float]],
        hybrid_results: List[Tuple[int, float, Dict]],
        chunks: List[str],
        k: int = 5,
    ):
        """Print comparison of search methods."""

        print("\n" + "=" * 100)
        print(f"SEARCH COMPARISON: '{query}'")
        print("=" * 100)

        print(f"\n[BM25 - LEXICAL SEARCH]")
        for i, (idx, score) in enumerate(bm25_results[:k], 1):
            print(f"  [{i}] Score: {score:.3f}")
            print(f"      {chunks[idx][:100]}...")

        print(f"\n[VECTOR SEARCH - SEMANTIC]")
        for i, (idx, score) in enumerate(vector_results[:k], 1):
            print(f"  [{i}] Score: {score:.3f}")
            print(f"      {chunks[idx][:100]}...")

        print(f"\n[HYBRID SEARCH - COMBINED]")
        for i, (idx, score, meta) in enumerate(hybrid_results[:k], 1):
            print(f"  [{i}] Score: {score:.3f} | {meta['sources']}")
            print(f"      {chunks[idx][:100]}...")

        print("=" * 100)

    def print_strategy_guide(self):
        """Print guide for choosing alpha value."""

        guide = """
╔═══════════════════════════════════════════════════════════════════╗
║           HYBRID SEARCH STRATEGY GUIDE                            ║
║           Choose alpha (vector weight) based on your needs        ║
╚═══════════════════════════════════════════════════════════════════╝

┌─ ALPHA VALUES ─────────────────────────────────────────────────┐
│                                                                 │
│ alpha = 0.3  (30% Vector)                                       │
│   ├─ Use when: Exact keywords are critical                     │
│   ├─ Example: Searching for specific tools/languages           │
│   └─ Strength: High precision for literal matches              │
│                                                                 │
│ alpha = 0.5  (50% Vector) [BALANCED]                           │
│   ├─ Use when: Need both keywords and semantic meaning         │
│   ├─ Example: Mixed queries                                    │
│   └─ Strength: Best for general Q&A                            │
│                                                                 │
│ alpha = 0.7  (70% Vector) [RECOMMENDED FOR CVs] ★              │
│   ├─ Use when: Semantic understanding matters more            │
│   ├─ Example: "Tell me about their experience"                │
│   └─ Strength: Understands intent and context                 │
│                                                                 │
│ alpha = 0.9  (90% Vector)                                       │
│   ├─ Use when: Pure semantic search needed                     │
│   ├─ Example: Similarity/recommendation tasks                  │
│   └─ Strength: Maximum semantic understanding                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

EXAMPLES FOR CV QUERIES:

Q: "What programming languages does John know?"
   → Use alpha = 0.3 (keywords matter: "programming", "languages")

Q: "Tell me about their recent job"
   → Use alpha = 0.7 (semantic: "recent" ≠ "current", etc.)

Q: "AI and machine learning experience"
   → Use alpha = 0.6 (mix: exact matches + synonyms like "LLM", "DL")

═══════════════════════════════════════════════════════════════════
"""

        print(guide)
