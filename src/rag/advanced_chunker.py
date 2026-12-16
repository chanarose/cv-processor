import re
from typing import List, Tuple

class RecursiveCharacterSplitter:
    """Recursive character text splitter for better chunk quality.

    Inspired by LangChain's RecursiveCharacterTextSplitter.
    Splits on progressively smaller separators to maintain coherence.
    """

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 100,
        separators: List[str] = None
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = separators or [
            "\n\n",      # Paragraph break
            "\n",        # Line break
            ". ",        # Sentence break
            " ",         # Word break
            ""           # Character break (fallback)
        ]

    def split_text(self, text: str) -> List[str]:
        """Split text recursively using separators."""
        return self._split_recursive(text, self.separators)

    def _split_recursive(self, text: str, separators: List[str]) -> List[str]:
        """Recursively split text on separators."""
        final_chunks = []
        separator = separators[-1]

        for s in separators:
            if s == "":
                separator = s
                break

            if re.search(r"\n\n", s):
                s = r"\n\n"
            elif re.search(r"\n", s):
                s = r"\n"
            else:
                s = re.escape(s)

            splits = re.split(s, text)

            if len(splits) > 1:
                separator = s
                break

        # Split recursively
        good_splits = []
        for sub_text in splits:
            if len(sub_text) < self.chunk_size:
                good_splits.append(sub_text)
            else:
                if good_splits:
                    merged_text = self._merge_splits(good_splits, separator)
                    final_chunks.extend(merged_text)
                    good_splits = []

                other_info = self._split_recursive(sub_text, separators[separators.index(separator) + 1:])
                final_chunks.extend(other_info)

        if good_splits:
            merged_text = self._merge_splits(good_splits, separator)
            final_chunks.extend(merged_text)

        return [chunk.strip() for chunk in final_chunks if chunk.strip()]

    def _merge_splits(self, splits: List[str], separator: str) -> List[str]:
        """Merge splits intelligently."""
        separator_len = len(separator) if separator else 0
        good_splits = []

        for s in splits:
            if len(s) < self.chunk_size:
                good_splits.append(s)
            else:
                if good_splits:
                    merged = self._merge_good_splits(good_splits, separator)
                    return merged
                else:
                    return [s]

        return self._merge_good_splits(good_splits, separator)

    def _merge_good_splits(self, good_splits: List[str], separator: str) -> List[str]:
        """Merge good splits into chunks."""
        separator_len = len(separator) if separator else 0
        chunks = []
        current_chunk = []
        current_length = 0

        for split in good_splits:
            split_len = len(split)

            if current_length + split_len + separator_len > self.chunk_size:
                if current_chunk:
                    merged = separator.join(current_chunk)
                    if merged:
                        chunks.append(merged)
                    current_chunk = []
                    current_length = 0

            current_chunk.append(split)
            current_length += split_len + separator_len

        if current_chunk:
            merged = separator.join(current_chunk)
            if merged:
                chunks.append(merged)

        return chunks

class CVSectionSplitter:
    """Split CV into sections with headers maintained."""

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.splitter = RecursiveCharacterSplitter(chunk_size, chunk_overlap)
        self.sections = {}

    def split_by_sections(self, text: str) -> List[Tuple[str, str]]:
        """Split CV by sections and return chunks with headers.

        Returns:
            List of tuples: (chunk_with_header, section_name)
        """
        self.sections = self._extract_sections(text)
        chunks_with_headers = []

        for section_name, section_content in self.sections.items():
            if not section_content.strip():
                continue

            # Split section content
            sub_chunks = self.splitter.split_text(section_content)

            for chunk in sub_chunks:
                chunk_with_header = f"[{section_name}]\n{chunk}"
                chunks_with_headers.append((chunk_with_header, section_name))

        return chunks_with_headers

    def _extract_sections(self, text: str) -> dict:
        """Extract CV sections by headers."""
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

def compare_splitting_strategies(text: str):
    """Compare different splitting strategies."""
    print("=" * 70)
    print("SPLITTING STRATEGY COMPARISON")
    print("=" * 70)

    # Strategy 1: Simple fixed splitter (old way)
    print("\n1️⃣ SIMPLE FIXED SPLITTER (old way)")
    print("-" * 70)
    chunks_simple = []
    for i in range(0, len(text), 500):
        chunk = text[i:i+500]
        if chunk.strip():
            chunks_simple.append(chunk)
    print(f"Total chunks: {len(chunks_simple)}")
    print(f"Sample chunk:\n{chunks_simple[0][:200]}...\n")

    # Strategy 2: Recursive character splitter (new way)
    print("2️⃣ RECURSIVE CHARACTER SPLITTER (new way)")
    print("-" * 70)
    splitter = RecursiveCharacterSplitter(chunk_size=500, chunk_overlap=100)
    chunks_recursive = splitter.split_text(text)
    print(f"Total chunks: {len(chunks_recursive)}")
    print(f"Sample chunk:\n{chunks_recursive[0][:200]}...\n")

    # Strategy 3: Section-aware splitter (best way)
    print("3️⃣ SECTION-AWARE SPLITTER (best way)")
    print("-" * 70)
    section_splitter = CVSectionSplitter(chunk_size=500, chunk_overlap=100)
    chunks_sections = section_splitter.split_by_sections(text)
    print(f"Total chunks: {len(chunks_sections)}")
    print(f"Sections found: {list(section_splitter.sections.keys())}")
    print(f"Sample chunk:\n{chunks_sections[0][0][:200]}...\n")

    print("=" * 70)
    print("COMPARISON SUMMARY")
    print("=" * 70)
    print(f"Simple:     {len(chunks_simple)} chunks (may break mid-sentence)")
    print(f"Recursive:  {len(chunks_recursive)} chunks (better coherence)")
    print(f"Sections:   {len(chunks_sections)} chunks (best - maintains context)")
    print("=" * 70)

if __name__ == "__main__":
    # Example usage
    sample_text = """
    EXPERIENCE

    Senior Software Engineer at TechCorp (2020-2023)
    Led development of Python microservices for payment processing.
    Managed a team of 5 engineers and improved system latency by 40%.

    SKILLS

    Languages: Python, JavaScript, Go
    Frameworks: Django, FastAPI, React
    Databases: PostgreSQL, MongoDB
    """

    splitter = RecursiveCharacterSplitter()
    chunks = splitter.split_text(sample_text)
    print("Recursive Splitter Results:")
    for i, chunk in enumerate(chunks, 1):
        print(f"\n[Chunk {i}]\n{chunk}")
