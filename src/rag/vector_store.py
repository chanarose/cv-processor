import os
import json
import re
import numpy as np
from typing import List, Tuple, Optional
from sentence_transformers import SentenceTransformer
import faiss

class VectorStore:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", store_path: str = "cv_store"):
        self.model = SentenceTransformer(model_name)
        self.store_path = store_path
        self.index = None
        self.chunks = []
        self.metadata = []

        os.makedirs(store_path, exist_ok=True)

    def _extract_sections(self, text: str) -> dict:
        """Extract sections from CV text with their headers."""
        sections = {}
        common_headers = [
            'EXPERIENCE', 'WORK EXPERIENCE', 'EMPLOYMENT',
            'EDUCATION', 'ACADEMIC',
            'SKILLS', 'TECHNICAL SKILLS', 'COMPETENCIES',
            'CERTIFICATION', 'CERTIFICATIONS',
            'PROJECTS', 'PORTFOLIO',
            'LANGUAGES',
            'SUMMARY', 'PROFILE', 'OBJECTIVE',
            'PUBLICATIONS', 'AWARDS', 'HONORS',
            'PERSONAL', 'ABOUT'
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
        """Add CV to vector store."""
        chunks = self.chunk_text(cv_text)

        embeddings = self.model.encode(chunks)

        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            self.chunks.append(chunk)
            self.metadata.append({
                "cv_id": cv_id,
                "chunk_id": i,
                "text": chunk
            })

        embeddings_array = np.array(embeddings).astype('float32')

        if self.index is None:
            self.index = faiss.IndexFlatL2(embeddings_array.shape[1])

        self.index.add(embeddings_array)

        self._save_store()

    def search(self, query: str, k: int = 5) -> List[Tuple[str, float]]:
        """Search for relevant chunks."""
        if self.index is None or len(self.chunks) == 0:
            return []

        query_embedding = self.model.encode([query])[0].astype('float32')
        query_embedding = np.array([query_embedding])

        distances, indices = self.index.search(query_embedding, min(k, len(self.chunks)))

        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.chunks):
                similarity = 1 / (1 + distance)
                results.append((self.chunks[idx], similarity))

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
