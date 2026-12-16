import os
import json
import re
import numpy as np
from typing import List, Tuple, Optional
import faiss
from rag.multilingual_embedder import MultilingualEmbedder

class VectorStore:
    def __init__(self, store_path: str = "cv_store", use_multilingual: bool = True):
        """
        Initialize vector store with multilingual embeddings.

        Args:
            store_path: Directory to store index and metadata
            use_multilingual: Use multilingual-e5-small model (supports Hebrew queries on English docs)
        """
        self.store_path = store_path
        self.index = None
        self.chunks = []
        self.metadata = []

        # Initialize multilingual embedder
        self.embedder = MultilingualEmbedder("intfloat/multilingual-e5-small")
        self.embedding_dim = self.embedder.get_embedding_dimension()

        os.makedirs(store_path, exist_ok=True)

    def _extract_sections(self, text: str) -> dict:
        """Extract sections from CV text with their headers."""
        sections = {}
        common_headers = [
            'PROFESSIONAL EXPERIENCE', 'PROFESSIONAL SUMMARY', 'PROFESSIONAL BACKGROUND',
            'WORK EXPERIENCE', 'EMPLOYMENT', 'EXPERIENCE',
            'CORE COMPETENCIES',
            'EDUCATION', 'ACADEMIC', 'ACADEMICS',
            'SKILLS', 'TECHNICAL SKILLS', 'COMPETENCIES',
            'CERTIFICATION', 'CERTIFICATIONS', 'LICENSES',
            'PROJECTS', 'PORTFOLIO', 'PUBLICATIONS',
            'LANGUAGES', 'LANGUAGE',
            'SUMMARY', 'PROFILE', 'OBJECTIVE', 'ABOUT',
            'AWARDS', 'HONORS',
            'PERSONAL',
        ]

        header_pattern = '|'.join(common_headers)
        pattern = rf'(?:^|\n)(?:{header_pattern})[:\s]*\n(.*?)(?=\n(?:{header_pattern})[:\s]*\n|\Z)'

        matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
        found_sections = False

        for match in matches:
            full_match = match.group(0)
            section_header = full_match.split('\n')[0].strip().rstrip(':').title()
            section_content = match.group(1)
            sections[section_header] = section_content
            found_sections = True

        if not found_sections:
            sections['General'] = text

        return sections

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        """Split text into overlapping chunks with section headers.

        Each chunk is prefixed with [Section Name] to preserve context.
        """
        sections = self._extract_sections(text)
        chunks_with_headers = []

        for section_name, section_content in sections.items():
            if not section_content.strip():
                continue

            start = 0
            section_text = section_content.strip()

            while start < len(section_text):
                end = min(start + chunk_size, len(section_text))
                chunk = section_text[start:end]

                if chunk.strip():
                    chunk_with_header = f"[{section_name}]\n{chunk}"
                    chunks_with_headers.append(chunk_with_header)

                start = end - overlap
                if start >= len(section_text) - overlap:
                    break

        return chunks_with_headers if chunks_with_headers else [f"[General]\n{text}"]

    def add_cv(self, cv_text: str, cv_id: str = "cv_1") -> None:
        """Add CV to vector store with multilingual embeddings."""
        chunks = self.chunk_text(cv_text)

        # Embed passages with "passage: " prefix
        embeddings = self.embedder.embed_passages(chunks)

        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            self.chunks.append(chunk)
            self.metadata.append({
                "cv_id": cv_id,
                "chunk_id": i,
                "text": chunk
            })

        embeddings_array = np.array(embeddings).astype('float32')

        # Use IndexFlatIP for cosine similarity (inner product with normalized embeddings)
        if self.index is None:
            self.index = faiss.IndexFlatIP(self.embedding_dim)

        self.index.add(embeddings_array)

        self._save_store()

    def search(self, query: str, k: int = 4) -> List[Tuple[str, float]]:
        """
        Search for relevant chunks using multilingual embeddings.
        Supports Hebrew queries on English/multilingual documents.

        Args:
            query: Query text (any language)
            k: Number of results to return (default 4)

        Returns:
            List of (chunk_text, similarity_score) tuples
        """
        if self.index is None or len(self.chunks) == 0:
            return []

        # Embed query with "query: " prefix
        query_embedding = self.embedder.embed_query(query)
        query_embedding = np.array([query_embedding]).astype('float32')

        # Search with IndexFlatIP (cosine similarity)
        scores, indices = self.index.search(query_embedding, min(k, len(self.chunks)))

        results = []
        for idx, score in zip(indices[0], scores[0]):
            if idx < len(self.chunks):
                # score is already cosine similarity (normalized dot product)
                results.append((self.chunks[idx], float(score)))

        return results

    def _save_store(self) -> None:
        """Save index and metadata to disk."""
        index_path = os.path.join(self.store_path, "index.faiss")
        metadata_path = os.path.join(self.store_path, "metadata.json")
        chunks_path = os.path.join(self.store_path, "chunks.json")

        faiss.write_index(self.index, index_path)

        with open(metadata_path, 'w') as f:
            json.dump(self.metadata, f)

        with open(chunks_path, 'w') as f:
            json.dump(self.chunks, f)

    def load_store(self) -> None:
        """Load index and metadata from disk."""
        index_path = os.path.join(self.store_path, "index.faiss")
        metadata_path = os.path.join(self.store_path, "metadata.json")
        chunks_path = os.path.join(self.store_path, "chunks.json")

        if os.path.exists(index_path):
            self.index = faiss.read_index(index_path)

        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                self.metadata = json.load(f)

        if os.path.exists(chunks_path):
            with open(chunks_path, 'r') as f:
                self.chunks = json.load(f)
