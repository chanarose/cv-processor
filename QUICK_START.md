# Quick Start Guide

## סרוקי התחלה מהירים

### שלב 1: התקנה
```bash
cd cv-processor
pip install -r requirements.txt
$env:ANTHROPIC_API_KEY="your-api-key"
```

### שלב 2: חילוץ נתונים מ-CV
```bash
python main.py resume.pdf
```

**פלט:**
```
📄 Loading CV from: resume.pdf
✓ CV loaded successfully (5234 characters)

🤖 Extracting CV data with AI Agent...
✓ Extraction successful!

Extracted Data:
----------------------------------------
Name: John Doe
Email: john@example.com
Phone: +1234567890
Skills: 8
  - Python
  - JavaScript
  - React
  ...
----------------------------------------

✓ Data saved to: resume_extracted.json

💡 Inspect vector store data:
   python inspect_vector_store.py
```

### שלב 3: הצגת מה שנשמר בוקטור DB
```bash
python inspect_vector_store.py
```

**פלט:**
```
======================================================================
🔍 VECTOR STORE INSPECTION
======================================================================

📊 INDEX INFORMATION:
  - Type: FAISS IndexFlatL2
  - Dimension: 384
  - Number of vectors: 15

📋 METADATA (15 chunks):

======================================================================
📦 STORED CHUNKS (with Section Headers)
======================================================================

[Chunk 1]
Length: 523 characters
Content:
[Experience]
Senior Software Engineer at TechCorp (2020-2023)
Led development of Python microservices for payment processing.
Managed a team of 5 engineers and improved system latency by 40%.
...

[Chunk 2]
Length: 456 characters
Content:
[Skills]
Languages: Python, JavaScript, Go
Frameworks: Django, FastAPI, React, Vue
Databases: PostgreSQL, MongoDB, Redis
...

======================================================================
📊 STORAGE STATISTICS
======================================================================
Total chunks: 15
Total metadata records: 15
Total characters stored: 7,234
Average chunk size: 482 characters

======================================================================
🏷️ SECTION DISTRIBUTION
======================================================================
  [Experience]: 5 chunks
  [Skills]: 3 chunks
  [Education]: 2 chunks
  [Projects]: 2 chunks
  [Certifications]: 2 chunks
  [Languages]: 1 chunk

======================================================================
💾 FILE SIZE INFORMATION
======================================================================
  index.faiss: 0.46 MB
  metadata.json: 0.03 KB
  chunks.json: 0.22 KB
```

### שלב 4: הצגת chunk ספציפי
```bash
python inspect_vector_store.py --chunk 2
```

**פלט:**
```
======================================================================
📄 CHUNK DETAILS #2
======================================================================

Section: [Skills]
Total lines: 8
Total characters: 456

Full content:

[Skills]
Languages: Python, JavaScript, Go, Java
Frameworks: Django, FastAPI, React, Vue
Databases: PostgreSQL, MongoDB, Redis
Cloud: AWS, Azure, GCP
DevOps: Docker, Kubernetes, Jenkins
Tools: Git, GitHub, Slack, Jira
```

### שלב 5: שאלות על ה-CV
```bash
python main.py --query
```

**דוגמאות שאלות:**
```
Question: How many years of experience does the candidate have?

Answer:
Based on the CV, the candidate has approximately 5 years of professional
experience. They worked as a Senior Software Engineer at TechCorp from
2020-2023 (3 years) and as a Software Engineer at StartupXYZ from
2018-2020 (2 years).

Sources:
  [1] (confidence: 0.92) [Experience]
      Senior Software Engineer at TechCorp (2020-2023)
  [2] (confidence: 0.88) [Experience]
      Software Engineer at StartupXYZ (2018-2020)
```

## 🗂️ פרויקט מלא

```
cv-processor/
├── main.py                      # הממשק הראשי
├── inspect_vector_store.py      # 🔍 צפה בנתונים שנשמרו
├── extraction_agent.py          # Agent עם Tools
├── vector_store.py              # FAISS Vector DB
├── query_engine.py              # מנוע שאלות RAG
├── document_loader.py           # טעינת PDF/DOCX
├── data_models.py               # Pydantic models
├── requirements.txt             # Dependencies
├── README.md                    # תיעוד מלא
├── VECTOR_DB_STRUCTURE.md       # איך נשמרים הנתונים
└── QUICK_START.md              # 👈 אתה כאן

cv_store/                        # מתיקיית Vector Store (נוצרה אחרי הרצה ראשונה)
├── index.faiss                 # Embeddings (וקטורים)
├── metadata.json               # מידע על chunks
└── chunks.json                 # טקסט עם כותרות
```

## 📊 ביצוע צפייה מלא

**ספרו לי:**
```
$ python main.py john_doe.pdf
$ python inspect_vector_store.py
$ python inspect_vector_store.py --chunk 0
$ python main.py --query
  > What are the core skills?
  > How much experience does the candidate have?
  > Which companies has the candidate worked for?
```

## 🔧 תיקיית Vector Store

**מהן הקבצים?**

```
cv_store/
│
├── index.faiss (0.5 MB)
│   └─ וקטורים סמנטיים (embeddings)
│      כל chunk = 384 מספרים
│      משתמש ב-FAISS search
│
├── metadata.json (0.03 KB)
│   └─ מידע על כל chunk
│      {
│        "cv_id": "cv_1",
│        "chunk_id": 0,
│        "text": "[Skills]\n..."
│      }
│
└── chunks.json (0.22 KB)
    └─ הטקסט עם כותרות סעיפים
       [
         "[Experience]\nTechCorp...",
         "[Skills]\nPython, JavaScript...",
         ...
       ]
```

## 💡 איך זה עובד?

```
1. טעינת CV
   resume.pdf → טקסט raw

2. זיהוי סעיפים
   "EXPERIENCE" → [Experience]
   "SKILLS" → [Skills]
   "EDUCATION" → [Education]

3. חלוקה ל-chunks
   קטע גדול → קטעים קטנים (500 chars)
   עם כותרת סעיף: "[Experience]\n..."

4. יצירת embeddings
   כל chunk → וקטור 384-ממדי
   משמעות סמנטית

5. שמירה
   index.faiss ← וקטורים
   chunks.json ← טקסט
   metadata.json ← מטא-דאטה

6. חיפוש
   שאלה → וקטור → חיפוש ב-FAISS
   → chunks דומים → קלוד → תשובה
```

## 🚀 פקודות שימושיות

```bash
# חילוץ
python main.py resume.pdf

# צפייה בוקטור DB
python inspect_vector_store.py

# צפייה בchunk ספציפי
python inspect_vector_store.py --chunk 3

# שאלות
python main.py --query

# למחוק ולהתחיל מחדש
rm -r cv_store/
python main.py resume.pdf
```

## ✅ תרופות כשיש בעיות

**בעיה: "No vector store found"**
```bash
# פתרון: חלץ קודם
python main.py resume.pdf
```

**בעיה: "Failed to load CV"**
```bash
# בדוק שהקובץ קיים ו-PDF/DOCX
dir resume.pdf
```

**בעיה: חזור לתחילה**
```bash
# מחק את הwector store
rm -r cv_store/
# יצור מחדש
python main.py resume.pdf
```

---

**תרגול:**
1. שלחו לי CV
2. אריץ את זה
3. תוכלו לראות כל הנתונים שנשמרים! 🎯
