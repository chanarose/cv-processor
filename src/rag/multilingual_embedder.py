"""
Multilingual Embedder using intfloat/multilingual-e5-small
Supports Hebrew queries on English/multilingual documents

The model processes both queries and passages differently:
- Queries: prefix with "query: "
- Passages: prefix with "passage: "
- Use normalize_embeddings=True for cosine similarity
"""

import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Union


class MultilingualEmbedder:
    """
    Multilingual E5 embedder for cross-lingual retrieval.
    Loads model once and reuses throughout session.
    """

    def __init__(self, model_name: str = "intfloat/multilingual-e5-small"):
        """
        Initialize embedder with multilingual-e5-small model.

        Args:
            model_name: HuggingFace model identifier
        """
        print(f"Loading {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
        print(f"Model loaded. Embedding dimension: {self.model.get_sentence_embedding_dimension()}")

    def embed_query(self, query: str) -> np.ndarray:
        """
        Embed a query with 'query: ' prefix.
        Supports any language (Hebrew, English, etc.)

        Args:
            query: Query text

        Returns:
            Normalized embedding vector
        """
        query_text = f"query: {query}"
        embedding = self.model.encode(
            query_text,
            normalize_embeddings=True
        )
        return embedding

    def embed_passages(self, passages: List[str]) -> np.ndarray:
        """
        Embed passages with 'passage: ' prefix.

        Args:
            passages: List of passage texts

        Returns:
            Array of normalized embeddings (n_passages, embedding_dim)
        """
        passage_texts = [f"passage: {passage}" for passage in passages]
        embeddings = self.model.encode(
            passage_texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        return embeddings

    def embed_single_passage(self, passage: str) -> np.ndarray:
        """
        Embed a single passage.

        Args:
            passage: Passage text

        Returns:
            Normalized embedding vector
        """
        passage_text = f"passage: {passage}"
        embedding = self.model.encode(
            passage_text,
            normalize_embeddings=True
        )
        return embedding

    @staticmethod
    def cosine_similarity(query_embedding: np.ndarray, passage_embeddings: np.ndarray) -> np.ndarray:
        """
        Compute cosine similarity between query and passages.
        Since embeddings are normalized, this is just dot product.

        Args:
            query_embedding: Query embedding (embedding_dim,)
            passage_embeddings: Passage embeddings (n_passages, embedding_dim)

        Returns:
            Similarity scores (n_passages,)
        """
        # With normalized embeddings, cosine similarity = dot product
        similarities = passage_embeddings @ query_embedding.T
        return similarities

    def get_embedding_dimension(self) -> int:
        """Get embedding dimension."""
        return self.model.get_sentence_embedding_dimension()
