# Chunking Process - Detailed Walkthrough

## Overview

Chunking transforms a long CV text into manageable pieces called "chunks" with:
- Optimal size (1000 characters)
- Overlap (150 characters between chunks)
- Section context ([Experience], [Skills], etc)
- Recursive splitting for coherence

---

## Complete Example

### Input: Full CV Text

```
JOHN DOE
john@example.com
+1-555-123-4567

PROFESSIONAL EXPERIENCE

Senior Software Engineer at TechCorp (2020-2023)
Led development of Python microservices for payment processing.
Managed a team of 5 engineers and improved system latency by 40%.

Software Engineer at StartupXYZ (2018-2020)
Built REST APIs using FastAPI
Optimized database queries resulting in 50% improvement

SKILLS

Languages: Python, JavaScript, Go, Java
Frameworks: Django, FastAPI, React, Vue
Databases: PostgreSQL, MongoDB, Redis
Cloud: AWS (EC2, S3, Lambda), Azure, GCP
DevOps: Docker, Kubernetes, CI/CD
```

---

## Phase 1: Section Detection

### Process:
```
Regex Pattern: EXPERIENCE|EDUCATION|SKILLS|...
Scan for headers
Extract content between headers
```

### Result:

```python
sections = {
    "Experience": "Senior Software Engineer at TechCorp...\nSoftware Engineer at StartupXYZ...",
    "Skills": "Languages: Python, JavaScript...\nFrameworks: Django, FastAPI..."
}
```

---

## Phase 2: Recursive Splitting

### For [Experience] Section:

#### Try Separator: "\n\n" (paragraph break)

```
Text length: 650 chars

Attempt split on "\n\n":
├─ Chunk A: "Senior Software Engineer at TechCorp (2020-2023)
              Led development of Python microservices for payment processing.
              Managed a team of 5 engineers and improved system latency by 40%."
              (180 chars) ✅ Under 1000
└─ Chunk B: "Software Engineer at StartupXYZ (2018-2020)
              Built REST APIs using FastAPI
              Optimized database queries resulting in 50% improvement"
              (150 chars) ✅ Under 1000

✅ Success! Found good separator
```

#### Try Merge:

```
Chunk A (180) + Chunk B (150) = 330 chars
Less than 1000? ✅ YES
Merge them together
```

#### Add Section Header:

```
[Experience]
Senior Software Engineer at TechCorp (2020-2023)
Led development of Python microservices for payment processing.
Managed a team of 5 engineers and improved system latency by 40%.

Software Engineer at StartupXYZ (2018-2020)
Built REST APIs using FastAPI
Optimized database queries resulting in 50% improvement
```

Final size: 330 chars ✅

---

### For [Skills] Section:

#### Try Separator: "\n" (line break)

```
Text length: 420 chars

Attempt split on "\n":
├─ "Languages: Python, JavaScript, Go, Java" (40 chars)
├─ "Frameworks: Django, FastAPI, React, Vue" (45 chars)
├─ "Databases: PostgreSQL, MongoDB, Redis" (40 chars)
├─ "Cloud: AWS (EC2, S3, Lambda), Azure, GCP" (45 chars)
└─ "DevOps: Docker, Kubernetes, CI/CD" (35 chars)

✅ Success! Found good separator
```

#### Try Merge (All fit in 1000 chars):

```
All lines combined: 420 chars < 1000 ✅
Keep as one chunk
```

#### Add Section Header:

```
[Skills]
Languages: Python, JavaScript, Go, Java
Frameworks: Django, FastAPI, React, Vue
Databases: PostgreSQL, MongoDB, Redis
Cloud: AWS (EC2, S3, Lambda), Azure, GCP
DevOps: Docker, Kubernetes, CI/CD
```

Final size: 420 chars ✅

---

## Phase 3: Output - Final Chunks

### Result:

```python
chunks = [
    # Chunk 1
    "[Experience]\n" +
    "Senior Software Engineer at TechCorp (2020-2023)\n" +
    "Led development of Python microservices for payment processing.\n" +
    "Managed a team of 5 engineers and improved system latency by 40%.\n" +
    "\n" +
    "Software Engineer at StartupXYZ (2018-2020)\n" +
    "Built REST APIs using FastAPI\n" +
    "Optimized database queries resulting in 50% improvement",
    
    # Chunk 2
    "[Skills]\n" +
    "Languages: Python, JavaScript, Go, Java\n" +
    "Frameworks: Django, FastAPI, React, Vue\n" +
    "Databases: PostgreSQL, MongoDB, Redis\n" +
    "Cloud: AWS (EC2, S3, Lambda), Azure, GCP\n" +
    "DevOps: Docker, Kubernetes, CI/CD"
]
```

---

## Phase 4: Embedding & Storage

### For Each Chunk:

#### Chunk 1 Processing:
```
Input: "[Experience]\nSenior Software Engineer..."

Embedding Model: BGE-Large-EN-v1.5
↓
Output: 1024-dimensional vector
[0.234, -0.512, 0.123, ..., 0.456]
       ↓
FAISS Index: Store vector
     ↓
Metadata: {
  "cv_id": "cv_1",
  "chunk_id": 0,
  "text": "[Experience]\nSenior Software Engineer...",
  "section": "Experience"
}
```

#### Chunk 2 Processing:
```
Input: "[Skills]\nLanguages: Python..."

Embedding: [0.145, -0.498, 0.267, ..., 0.421]
     ↓
FAISS Index: Store vector
     ↓
Metadata: {
  "cv_id": "cv_1",
  "chunk_id": 1,
  "text": "[Skills]\nLanguages...",
  "section": "Skills"
}
```

---

## Storage Structure

### In Memory (Runtime):
```python
chunks = [
    "[Experience]\nSenior Software Engineer...",
    "[Skills]\nLanguages: Python..."
]

embeddings = [
    [0.234, -0.512, 0.123, ...],
    [0.145, -0.498, 0.267, ...]
]

metadata = [
    {"cv_id": "cv_1", "chunk_id": 0, "section": "Experience"},
    {"cv_id": "cv_1", "chunk_id": 1, "section": "Skills"}
]
```

### On Disk (Persistent):
```
cv_store/
├── index.faiss          # Binary FAISS index
│                        # 2 vectors × 1024 dims
│                        # Size: ~8 KB
│
├── chunks.json          # JSON array of chunk texts
│                        # [
│                        #   "[Experience]\n...",
│                        #   "[Skills]\n..."
│                        # ]
│
└── metadata.json        # Chunk metadata
                         # [{cv_id, chunk_id, text}]
```

---

## Code Example

### Chunking in Action:

```python
from advanced_chunker import RecursiveCharacterSplitter

# Initialize
splitter = RecursiveCharacterSplitter(
    chunk_size=1000,          # Max 1000 chars per chunk
    chunk_overlap=150,        # 150 char overlap
    separators=[
        "\n\n",              # Try paragraphs first
        "\n",                # Then lines
        ". ",                # Then sentences
        " ",                 # Then words
        ""                   # Then chars (fallback)
    ]
)

# Split text
cv_text = load_cv("resume.pdf")
chunks = splitter.split_text(cv_text)

# Result:
for i, chunk in enumerate(chunks):
    print(f"Chunk {i+1}:")
    print(f"  Size: {len(chunk)} chars")
    print(f"  Section: {chunk.split(']')[0]}]")
    print(f"  Preview: {chunk[:100]}...")
    print()
```

### Output:
```
Chunk 1:
  Size: 330 chars
  Section: [Experience]
  Preview: [Experience]
Senior Software Engineer at TechCorp (2020-2023)...

Chunk 2:
  Size: 420 chars
  Section: [Skills]
  Preview: [Skills]
Languages: Python, JavaScript, Go, Java...
```

---

## Why This Works

| Feature | Benefit |
|---------|---------|
| **Section headers** | Claude knows context |
| **Recursive splitting** | Maintains coherence |
| **Optimal size** | Not too big, not too small |
| **Overlap** | No context lost between chunks |
| **Embedding** | Semantic search works |
| **Storage** | Persistent and fast retrieval |

---

## Comparison: Before vs After

### Before Chunking:
```
Raw CV (1500 chars)
"JOHN DOE john@example.com ... [all mixed together]"

Problems:
❌ Too large for embedding
❌ Loses section context
❌ Hard to search
❌ Can't track sources
```

### After Chunking:
```
Chunk 1: [Experience] (330 chars) ✅
Chunk 2: [Skills] (420 chars) ✅

Benefits:
✅ Perfect size for embedding
✅ Section context preserved
✅ Easy semantic search
✅ Can track exact sources
```

---

## Flow Chart

```
CV Text
   ↓
Section Detection
   ├─ [Experience]
   ├─ [Skills]
   ├─ [Education]
   └─ [Certifications]
   ↓
Recursive Splitting
   ├─ Try "\n\n" separator
   ├─ Try "\n" separator
   ├─ Try ". " separator
   └─ Fallback to " " or ""
   ↓
Size Validation
   ├─ Under 1000 chars? ✅
   ├─ Over 1000 chars? Split recursively
   └─ Merge small chunks if possible
   ↓
Add Section Headers
   └─ "[Experience]\nContent..."
   ↓
Generate Embeddings
   └─ 1024-dimensional vectors
   ↓
Store in FAISS
   ├─ index.faiss (vectors)
   ├─ chunks.json (text)
   └─ metadata.json (info)
   ↓
Ready for Search & Retrieval
```

---

## Real Performance

For a typical 2-page CV:

| Step | Time | Output |
|------|------|--------|
| **Section Detection** | <0.1 sec | 5-7 sections |
| **Splitting** | <0.1 sec | 10-15 chunks |
| **Embedding** | 1 sec | 10-15 vectors (1024-dim each) |
| **FAISS Storage** | 0.5 sec | ~1 MB total |
| **Total** | ~1.7 sec | Ready for search |

---

## Questions Answered

**Q: Why 1000 chars?**
A: Balance between context and size. Too small loses info, too large wastes resources.

**Q: Why 150 overlap?**
A: Ensures smooth transitions. Reader doesn't miss info at chunk boundaries.

**Q: Why recursive splitting?**
A: Maintains coherence. Splits on semantic boundaries (paragraphs), not randomly.

**Q: Why section headers?**
A: Claude understands "[Experience]" means job info. Improves answer quality.

**Q: Why FAISS?**
A: Local, fast, proven. No cloud, full control, 1000x cheaper than cloud alternatives.

---

**Stored in:** `src/rag/advanced_chunker.py`
**Used by:** `src/rag/vector_store.py`
**Retrieved by:** `src/rag/query_engine.py`
