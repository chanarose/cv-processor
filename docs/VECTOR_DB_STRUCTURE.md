# Vector Database Structure - How Data is Stored

כיצד הנתונים נשמרים ב-Vector DB (עברית למטה)

## Overview

The vector store saves CV data in three files:

```
cv_store/
├── index.faiss          # Vector embeddings (binary)
├── metadata.json        # Chunk metadata
└── chunks.json          # Actual text chunks with headers
```

## File Details

### 1. `chunks.json` - The Text Data

Each chunk is stored with its section header:

```json
[
  "[Experience]\nSenior Software Engineer at TechCorp (2020-2023)\nLed development of Python microservices\nManaged team of 5 engineers",
  
  "[Experience]\nSoftware Engineer at StartupXYZ (2018-2020)\nBuilt REST APIs using FastAPI\nOptimized database queries",
  
  "[Education]\nBS Computer Science, State University (2018)\nGPA: 3.8/4.0\nRelevant Coursework: Data Structures, Algorithms, Databases",
  
  "[Skills]\nProgramming Languages: Python, JavaScript, Go, Java\nFrameworks: Django, FastAPI, React, Vue\nDatabases: PostgreSQL, MongoDB, Redis",
  
  "[Skills]\nCloud Services: AWS (EC2, S3, Lambda), Azure, GCP\nDevOps: Docker, Kubernetes, CI/CD\nTools: Git, GitHub, Docker, Jenkins"
]
```

**Key features:**
- Section header preserved: `[Experience]`, `[Skills]`, `[Education]`, etc.
- Text is chunked (default 500 chars with 100 char overlap)
- Each chunk contains complete section information

### 2. `metadata.json` - Chunk Information

```json
[
  {
    "cv_id": "cv_1",
    "chunk_id": 0,
    "text": "[Experience]\nSenior Software Engineer at TechCorp..."
  },
  {
    "cv_id": "cv_1",
    "chunk_id": 1,
    "text": "[Experience]\nSoftware Engineer at StartupXYZ..."
  },
  {
    "cv_id": "cv_1",
    "chunk_id": 2,
    "text": "[Education]\nBS Computer Science, State University..."
  }
]
```

**Fields:**
- `cv_id`: Identifier for the CV (supports multiple CVs)
- `chunk_id`: Unique chunk number within the CV
- `text`: Full chunk text with section header

### 3. `index.faiss` - Vector Embeddings (Binary)

FAISS index stores:
- **Type**: IndexFlatL2 (Euclidean distance)
- **Dimension**: 384 (from all-MiniLM-L6-v2 model)
- **Data**: Dense vectors for each chunk

Each vector represents the semantic meaning of the chunk.

```
Chunk 0 → [0.234, -0.512, 0.123, ..., 0.456]  (384 dimensions)
Chunk 1 → [0.212, -0.498, 0.145, ..., 0.467]
Chunk 2 → [0.189, -0.521, 0.156, ..., 0.445]
...
```

## Data Flow

```
                     ┌─────────────────┐
                     │   CV File       │
                     │ (PDF/DOCX)      │
                     └────────┬────────┘
                              │
                              ▼
                    ┌──────────────────────┐
                    │  Document Loader    │
                    │  load_cv()          │
                    └────────┬────────────┘
                             │
                             ▼
                  ┌──────────────────────────┐
                  │  Text Extraction        │
                  │  cv_text = raw string   │
                  └────────┬─────────────────┘
                           │
                           ▼
            ┌──────────────────────────────────┐
            │  Section Detection               │
            │  _extract_sections()             │
            │  - Experience                    │
            │  - Education                     │
            │  - Skills                        │
            │  - Certifications                │
            └────────┬──────────────────────────┘
                     │
                     ▼
        ┌────────────────────────────────────────┐
        │  Chunking                              │
        │  chunk_text()                          │
        │  - Split each section (500 chars)      │
        │  - Add section header to each chunk    │
        │  - 100-char overlap between chunks     │
        └────────┬───────────────────────────────┘
                 │
                 ▼
    ┌────────────────────────────────────────────┐
    │  Embedding Generation                      │
    │  SentenceTransformer.encode()              │
    │  - all-MiniLM-L6-v2 model                  │
    │  - 384-dim vectors                         │
    └────────┬─────────────────────────────────────┘
             │
             ▼
   ┌─────────────────────────────────────────────┐
   │  Store in FAISS                             │
   │  - index.faiss (384-dim vectors)            │
   │  - chunks.json (text with headers)          │
   │  - metadata.json (CV info)                  │
   └─────────────────────────────────────────────┘
```

## Example: What Gets Saved

### Original CV (Partial)
```
EXPERIENCE

Senior Software Engineer at TechCorp (2020-2023)
Led development of Python microservices for payment processing.
Managed a team of 5 engineers and improved system latency by 40%.

SKILLS

Languages: Python, JavaScript, Go
Frameworks: Django, FastAPI, React
Databases: PostgreSQL, MongoDB, Redis
```

### After Processing

**chunks.json:**
```json
[
  "[Experience]\nSenior Software Engineer at TechCorp (2020-2023)\nLed development of Python microservices for payment processing.\nManaged a team of 5 engineers and improved system latency by 40%.",
  
  "[Skills]\nLanguages: Python, JavaScript, Go\nFrameworks: Django, FastAPI, React\nDatabases: PostgreSQL, MongoDB, Redis"
]
```

**metadata.json:**
```json
[
  {
    "cv_id": "cv_1",
    "chunk_id": 0,
    "text": "[Experience]\nSenior Software Engineer..."
  },
  {
    "cv_id": "cv_1", 
    "chunk_id": 1,
    "text": "[Skills]\nLanguages: Python, JavaScript, Go..."
  }
]
```

**index.faiss:**
```
Vector 0: [0.123, -0.456, 0.789, ..., 0.234]  (384 dims)
Vector 1: [0.111, -0.422, 0.801, ..., 0.267]  (384 dims)
```

## How Search Works

```
User Question: "What programming languages does the candidate know?"
        │
        ▼
   Encode question to 384-dim vector
   Q_vector = [0.145, -0.512, 0.234, ..., 0.456]
        │
        ▼
   Search FAISS index (find most similar)
   - Calculate distances to all chunk vectors
   - Return top 5 most similar chunks
        │
        ▼
   Retrieved chunks with headers:
   "[Skills]
    Languages: Python, JavaScript, Go"
        │
        ▼
   Send to Claude with question
        │
        ▼
   Claude generates answer:
   "The candidate knows Python, JavaScript, and Go"
```

## Inspection Commands

### View All Chunks and Statistics
```bash
python inspect_vector_store.py
```

Output shows:
- Total number of vectors/chunks
- Storage size
- Section distribution
- Sample chunk content

### View Specific Chunk
```bash
python inspect_vector_store.py --chunk 2
```

Shows:
- Full chunk text with header
- Character count
- Lines count

## Supported Sections

The system automatically detects these sections:
- Experience / Work Experience / Employment
- Education / Academic
- Skills / Technical Skills / Competencies
- Certification / Certifications
- Projects / Portfolio
- Languages
- Summary / Profile / Objective
- Publications
- Awards / Honors
- Personal / About

Each is tagged with its header when stored.

## Storage Efficiency

**Example sizes (for a 2-page CV):**
- Original CV: 10 KB (PDF)
- chunks.json: 15-20 KB (text data)
- metadata.json: 2-3 KB (metadata)
- index.faiss: 1-2 MB (embeddings - most of the space)

**Embedding dimension: 384**
- Each vector = 384 floats × 4 bytes = 1,536 bytes
- 100 chunks = ~150 KB

## Multiple CVs

The system supports multiple CVs:
```json
[
  {"cv_id": "cv_1", "chunk_id": 0, ...},
  {"cv_id": "cv_2", "chunk_id": 0, ...},
  {"cv_id": "cv_3", "chunk_id": 0, ...}
]
```

Currently searches across all stored CVs.

---

## עברית - מבנה מסד וקטור

### איך הנתונים נשמרים:

**chunks.json** - טקסט עם כותרות סעיף:
```
[Experience]
מהנדס בכירים ב-TechCorp (2020-2023)
...

[Skills]
שפות: Python, JavaScript, Go
...
```

**metadata.json** - מידע על כל chunk:
- CV ID (איזה קורות חיים)
- Chunk ID (מספר החלק)
- Text (הטקסט עצמו)

**index.faiss** - וקטורים (הטבעות סמנטיות):
- כל chunk יש וקטור של 384 מספרים
- מאחסן את המשמעות הסמנטית

### צו עבודה:
1. טעינת CV
2. זיהוי סעיפים (ניסיון, השכלה, כישורים)
3. חלוקה ל-chunks עם כותרות סעיף
4. יצירת embeddings (וקטורים)
5. שמירה ב-FAISS

### בעת שאלה:
1. הוספה של השאלה לוקטור
2. חיפוש chunks דומים ב-FAISS
3. העברת chunks לקלוד
4. קלוד מייצר תשובה
