# בדיוק מה נשמר בJSON? 📁

## **תרגול אמיתי מהסיסטם**

כשהרצנו `demo_shai.py`, יצרנו אותם קבצים:

```
cv_store/
├── index.faiss        ← Binary vectors (FAISS uses, not text)
├── chunks.json        ← Original text chunks ONLY
└── metadata.json      ← Metadata about chunks
```

---

## **1️⃣ chunks.json - מה בו?**

**מבנה:**
```json
[
  "chunk_0_text_here",
  "chunk_1_text_here",
  "chunk_2_text_here"
]
```

**דוגמא אמיתית מהסיסטם:**

```json
[
  "Sarah Johnson\nsarah@techmail.com | (555) 987-6543\n\nPROFESSIONAL EXPERIENCE\nSenior Data Scientist | AI Corp | 2022 - Present\n- Built machine learning pipelines in Python\n- Deployed models using TensorFlow and PyTorch\n- Improved model accuracy by 35%\n\nData Analyst | DataSystems | 2020 - 2022\n- Analyzed 10M+ records using SQL and Pandas\n- Created dashboards in Tableau",
  
  "EDUCATION\nMaster of Science | Computer Science | Tech University | 2020\n\nSKILLS\nPython, SQL, TensorFlow, PyTorch, Pandas, Tableau, AWS"
]
```

**מה זה?**
- Simple array של strings
- כל string = one chunk של CV
- **זה בדיוק הטקסט המקורי** - לא embedded, לא compressed
- כשנמצא chunk בFAISS, אנחנו משתמשים בהאינדקס להביא את הטקסט מכאן

**למה צריך?**
- כדי להחזיר לאדם את הטקסט האמיתי
- לא יכול לשחזר מוקטור - זה דרך אחת בלבד!

---

## **2️⃣ metadata.json - מה בו?**

**מבנה:**
```json
[
  {
    "cv_id": "cv_1",
    "chunk_id": 0,
    "section": "PROFESSIONAL EXPERIENCE",
    "text": "chunk text here"
  },
  {
    "cv_id": "cv_1",
    "chunk_id": 1,
    "section": "EDUCATION",
    "text": "another chunk text"
  }
]
```

**דוגמא אמיתית מהסיסטם:**

```json
[
  {
    "cv_id": "cv_1",
    "chunk_id": 0,
    "text": "Sarah Johnson\nsarah@techmail.com | (555) 987-6543\n\nPROFESSIONAL EXPERIENCE\nSenior Data Scientist | AI Corp | 2022 - Present\n- Built machine learning pipelines in Python\n- Deployed models using TensorFlow and PyTorch\n- Improved model accuracy by 35%\n\nData Analyst | DataSystems | 2020 - 2022\n- Analyzed 10M+ records using SQL and Pandas\n- Created dashboards in Tableau"
  },
  {
    "cv_id": "cv_1",
    "chunk_id": 1,
    "text": "EDUCATION\nMaster of Science | Computer Science | Tech University | 2020\n\nSKILLS\nPython, SQL, TensorFlow, PyTorch, Pandas, Tableau, AWS"
  }
]
```

**מה זה?**
- Array של objects
- כל object = chunk עם metadata
- `cv_id`: איזה CV זה משתייך אליו (רומז לעתיד - multi-CV support)
- `chunk_id`: מספר הchunk (0, 1, 2...)
- `section`: ✅ איזה section הchunk שייך אליו
- `text`: הטקסט המקורי

**למה צריך?**
- להעקוב אחר קשרים בין chunks
- רומז לעתיד - אם יהיו הרבה CVs, אנחנו יכולים לשמור אותם כולם
- Audit trail - לדעת מאיפה כל chunk בא
- Section context - לדעת באיזה חלק CV הוא מופיע

---

## **3️⃣ index.faiss - מה בו?**

**מבנה:**
```
Binary file (not human readable)
└─ Contains 384-dimensional vectors
   ├─ Vector for chunk 0
   ├─ Vector for chunk 1
   └─ Vector for chunk 2
```

**דוגמא מה שנשמר:**
```
index.faiss = Binary representation of:
  Chunk 0 vector: [0.521, -0.213, 0.445, -0.098, ..., 0.089]  (384 floats)
  Chunk 1 vector: [0.498, -0.189, 0.467, 0.125, ..., -0.134]  (384 floats)
  ...
```

**מה זה?**
- FAISS binary index
- Contains vectors ONLY (numbers, not text)
- 384-dimensional for each chunk
- Not readable as text (binary format)

**למה צריך?**
- Fast similarity search (cosine distance calculations)
- Not for displaying to users - purely for search speed

---

## **השוואה: מה בכל קובץ**

| קובץ | מה בו | Why | Readable? |
|------|-------|-----|-----------|
| **chunks.json** | ✓ Original text chunks | Retrieve & display | ✓ Yes |
| **metadata.json** | ✓ Chunk IDs + section + metadata | Track relationships & context | ✓ Yes |
| **index.faiss** | ✗ Vectors (384-dim) | Fast search | ✗ Binary |

---

## **בפרקטיקה: איך משתמשים?**

### **Upload CV (happens once)**

```python
cv_text = "Sarah Johnson..."
                ↓
        Chunk → Embed
                ↓
        Save:
        ├─ Vector → index.faiss
        ├─ Text → chunks.json
        └─ Metadata → metadata.json
```

### **Ask Question (happens each query)**

```python
question = "כמה שנות ניסיון?"
                ↓
        Embed question
                ↓
        Search in index.faiss
        Find: chunk_id = 0 (similarity = 0.89)
                ↓
        Lookup in chunks.json
        Get: "Senior Data Scientist | AI Corp | 2022-Present"
                ↓
        Show to user ✓
```

---

## **Size Comparison**

| File | Size | Content |
|------|------|---------|
| chunks.json | 524 bytes | 2 chunks text (~100 words total) |
| metadata.json | 608 bytes | 2 chunks metadata |
| index.faiss | 3117 bytes | 2 vectors × 384 dimensions |

**Total: ~4.2 KB for 2 chunks**

If you had 1000 CVs with 50 chunks each:
- chunks.json: ~50MB (original text)
- index.faiss: ~156MB (50,000 vectors × 384 × 4 bytes)
- metadata.json: ~5MB

---

## **תשובה לראיון**

**Q: "מה נשמר בJSON?"**

**A:**
"Two JSON files:

1. **chunks.json**: Array של chunks - הטקסט המקורי בדיוק
   - פשוט list של strings
   - משמש להצגה למשתמש
   - כמו cache של הטקסט

2. **metadata.json**: Array של objects עם IDs
   - Tracks cv_id, chunk_id
   - Future-proof if we add more CVs
   - Audit trail

Plus FAISS binary file with vectors (not JSON, binary format).

Together:
- chunks.json = retrieves and displays text
- metadata.json = tracks relationships
- index.faiss = enables fast search"
```

---

## **Quick Visual**

```
When question comes:

Question: "כמה שנות ניסיון?"
   ↓
Embed → Search index.faiss
   ↓
Find: "chunk_0 matches with score 0.89"
   ↓
Lookup chunks.json[0]
   ↓
Get: "Sarah Johnson... Senior Data Scientist 2022-Present..."
   ↓
Show to user ✓

JSON used only for retrieval, not for search speed!
```

---

## **זכור**

- **chunks.json** = Text (what user sees)
- **metadata.json** = Tracking (which CV, which chunk)
- **index.faiss** = Vectors (how we search fast)

All three together = complete system ✓
