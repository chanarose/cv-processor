import os
import json
import numpy as np
from pathlib import Path
import faiss

def inspect_vector_store(store_path: str = "cv_store"):
    """Inspect and display what's inside the vector store."""

    if not os.path.exists(store_path):
        print(f"❌ Vector store not found at: {store_path}")
        print("💡 First run: python main.py <cv_file>")
        return

    print("=" * 70)
    print("🔍 VECTOR STORE INSPECTION")
    print("=" * 70)

    index_path = os.path.join(store_path, "index.faiss")
    metadata_path = os.path.join(store_path, "metadata.json")
    chunks_path = os.path.join(store_path, "chunks.json")

    index = None
    metadata = []
    chunks = []

    if os.path.exists(index_path):
        index = faiss.read_index(index_path)
        print(f"\n📊 INDEX INFORMATION:")
        print(f"  - Type: FAISS IndexFlatL2")
        print(f"  - Dimension: {index.d}")
        print(f"  - Number of vectors: {index.ntotal}")

    if os.path.exists(metadata_path):
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        print(f"\n📋 METADATA ({len(metadata)} chunks):")

    if os.path.exists(chunks_path):
        with open(chunks_path, 'r', encoding='utf-8') as f:
            chunks = json.load(f)

    print(f"\n" + "=" * 70)
    print("📦 STORED CHUNKS (with Section Headers)")
    print("=" * 70)

    if not chunks:
        print("❌ No chunks found")
        return

    for i, chunk in enumerate(chunks[:10], 1):
        print(f"\n[Chunk {i}]")
        print(f"Length: {len(chunk)} characters")

        lines = chunk.split('\n')
        section_header = lines[0] if lines else "Unknown"

        preview = '\n'.join(lines[:8])
        if len(lines) > 8:
            preview += f"\n... ({len(lines) - 8} more lines)"

        print(f"Content:\n{preview}")
        print("-" * 70)

    if len(chunks) > 10:
        print(f"\n... and {len(chunks) - 10} more chunks")

    print(f"\n" + "=" * 70)
    print("📊 STORAGE STATISTICS")
    print("=" * 70)
    print(f"Total chunks: {len(chunks)}")
    print(f"Total metadata records: {len(metadata)}")

    total_chars = sum(len(chunk) for chunk in chunks)
    print(f"Total characters stored: {total_chars:,}")
    print(f"Average chunk size: {total_chars // len(chunks) if chunks else 0} characters")

    print(f"\n" + "=" * 70)
    print("🏷️ SECTION DISTRIBUTION")
    print("=" * 70)

    sections = {}
    for chunk in chunks:
        lines = chunk.split('\n')
        section = lines[0] if lines else "Unknown"
        section = section.strip('[]')
        sections[section] = sections.get(section, 0) + 1

    for section, count in sorted(sections.items(), key=lambda x: x[1], reverse=True):
        print(f"  [{section}]: {count} chunks")

    print(f"\n" + "=" * 70)
    print("💾 FILE SIZE INFORMATION")
    print("=" * 70)

    if os.path.exists(index_path):
        size_mb = os.path.getsize(index_path) / (1024 * 1024)
        print(f"  index.faiss: {size_mb:.2f} MB")

    if os.path.exists(metadata_path):
        size_kb = os.path.getsize(metadata_path) / 1024
        print(f"  metadata.json: {size_kb:.2f} KB")

    if os.path.exists(chunks_path):
        size_kb = os.path.getsize(chunks_path) / 1024
        print(f"  chunks.json: {size_kb:.2f} KB")

    print(f"\n" + "=" * 70)
    print("🔗 METADATA STRUCTURE")
    print("=" * 70)

    if metadata:
        print(f"\nSample metadata for first 3 chunks:\n")
        for meta in metadata[:3]:
            print(f"  CV ID: {meta.get('cv_id')}")
            print(f"  Chunk ID: {meta.get('chunk_id')}")
            print(f"  Text preview: {meta.get('text', '')[:100]}...")
            print()

    print("=" * 70)
    print("✅ INSPECTION COMPLETE")
    print("=" * 70)

def show_chunk_details(store_path: str = "cv_store", chunk_num: int = 0):
    """Show detailed information about a specific chunk."""

    chunks_path = os.path.join(store_path, "chunks.json")

    if not os.path.exists(chunks_path):
        print(f"❌ Chunks file not found at: {chunks_path}")
        return

    with open(chunks_path, 'r', encoding='utf-8') as f:
        chunks = json.load(f)

    if chunk_num >= len(chunks):
        print(f"❌ Chunk {chunk_num} not found. Available chunks: 0-{len(chunks)-1}")
        return

    chunk = chunks[chunk_num]

    print("=" * 70)
    print(f"📄 CHUNK DETAILS #{chunk_num}")
    print("=" * 70)

    lines = chunk.split('\n')
    section = lines[0] if lines else "Unknown"

    print(f"\nSection: {section}")
    print(f"Total lines: {len(lines)}")
    print(f"Total characters: {len(chunk)}")

    print(f"\nFull content:\n")
    print(chunk)

    print("\n" + "=" * 70)

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--chunk":
        chunk_num = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        show_chunk_details(chunk_num=chunk_num)
    else:
        inspect_vector_store()
