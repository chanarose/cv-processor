# Gradio Web Interface Guide

## 🎨 Overview

The application now includes a modern web interface built with **Gradio**, featuring three main tabs:

1. **📤 Upload & Index Resume** - Process and index your CV
2. **💬 Ask Questions** - Chat with AI about your resume
3. **⭐ Professional Critique** - Get AI-powered resume analysis

## 🚀 Starting the Web Interface

```bash
cd cv-processor
pip install gradio>=4.0.0
python app.py
```

Gradio will output:
```
Running on http://127.0.0.1:7860
```

Open this URL in your browser.

## 📑 Tabs Explained

### Tab 1: 📤 Upload & Index Resume

**Purpose:** Upload your CV and prepare it for analysis

**Steps:**
1. Click "Choose Resume File"
2. Select your PDF, DOCX, or DOC file
3. Click "🔄 Process and Index Resume"
4. Wait for processing to complete

**What Happens Behind the Scenes:**
```
1. Document Loading
   └─ Extracts text from PDF/DOCX using PyPDF / python-docx

2. AI Extraction (Agent with Tools)
   ├─ validate_email: Checks email format
   ├─ validate_phone: Validates phone number
   ├─ validate_names: Normalizes names
   └─ extract_skills: Finds technologies

3. Section Detection
   └─ Identifies: Experience, Education, Skills, etc.

4. Chunking with Headers
   └─ Splits into manageable chunks
   └─ Adds section headers: [Experience], [Skills], ...

5. Embedding Generation
   └─ sentence-transformers converts to 384-dim vectors

6. Vector Store Creation
   └─ FAISS index created for fast search
   └─ Saved in cv_store/ directory

✅ Ready for Q&A and Critique!
```

**Output:**
```
✅ Resume Processed Successfully!

📄 File: resume.pdf
📏 Size: 5234 characters

Extracted Information:
- 👤 Name: John Doe
- 📧 Email: john@example.com
- 📱 Phone: +1234567890
- 🛠️ Skills: 8 technologies

Vector Store Created:
- Chunks: 15-20 (depending on content)
- Embeddings: 384-dimensional
- Storage: Ready for Q&A queries
```

**Features:**
- ✅ Support for PDF, DOCX, DOC formats
- ✅ AI-powered data extraction
- ✅ Automatic section detection
- ✅ Validation of contact information
- ✅ Skill identification
- 🗑️ **Clear Data** button to reset everything

---

### Tab 2: 💬 Ask Questions

**Purpose:** Ask natural language questions about your resume

**How It Works:**

1. **Question Processing:**
   - Your question is converted to a 384-dimensional vector
   - FAISS index searches for similar chunks

2. **Context Retrieval:**
   - Top 5 most similar chunks are retrieved
   - Each chunk includes its section header ([Experience], [Skills], etc.)

3. **Answer Generation:**
   - Claude reads your question + relevant chunks
   - Generates a contextual, well-sourced answer

4. **Source Attribution:**
   - Shows which CV sections support the answer
   - Confidence scores for each source

**Example Questions:**

```
"What are my main technical skills?"
↓
Answer:
Based on the CV, your main technical skills include:
- Python, JavaScript, Go
- React, Django, FastAPI
- AWS, Docker, Kubernetes
(+ sources and confidence scores)

---

"How much professional experience do I have?"
↓
Answer:
You have approximately 7 years of professional experience:
- Senior Engineer at TechCorp: 3 years
- Software Engineer at StartupXYZ: 2 years
- Intern at ABC Corp: 2 years
(+ sources)

---

"Did I work for security-related companies?"
↓
Answer:
Based on your CV, you didn't work specifically for security
companies, but you have experience with:
- Security protocols in backend development
- Database security best practices
- API authentication and authorization
(+ sources)
```

**Features:**
- 🤖 Natural language understanding
- 🎯 Context-aware answers
- 📍 Source attribution with confidence
- 💡 Examples provided
- 🔍 RAG-based retrieval

---

### Tab 3: ⭐ Professional Critique

**Purpose:** Get comprehensive, AI-powered resume analysis

**What You Get:**

1. **Strengths**
   - What's good about your resume
   - Impressive qualifications
   - Well-documented achievements

2. **Areas for Improvement**
   - Formatting suggestions
   - Content gaps
   - Weak sections

3. **Missing Information**
   - Important details not included
   - Recommended additions
   - Career highlights to add

4. **Suggested Career Paths**
   - Based on your skills/experience
   - Recommended next steps
   - Potential job titles

5. **Action Items**
   - Specific improvements to make
   - Prioritized recommendations
   - Quick wins and long-term changes

**Example Output:**

```
🎯 Professional Resume Critique

STRENGTHS
✓ Strong technical foundation with diverse programming languages
✓ Progressive career growth (2+ promotions)
✓ Leadership experience managing 5+ engineers
✓ Cloud infrastructure expertise (AWS, GCP)

AREAS FOR IMPROVEMENT
⚠ Missing metrics/impact numbers on achievements
⚠ Outdated skills section format
⚠ No certifications listed
⚠ Vague descriptions of project scope

MISSING INFORMATION
○ Specific revenue/metric impact of projects
○ Professional certifications (AWS, Kubernetes, etc.)
○ Open source contributions
○ Technical talks/presentations

SUGGESTED CAREER PATHS
1. Senior Staff Engineer → Technical Leadership Track
2. Engineering Manager → People Leadership Track
3. Principal Architect → System Design Expert
4. DevOps Engineer → Infrastructure Specialist

ACTION ITEMS
Priority 1 (This Week):
□ Add quantifiable metrics to job descriptions
□ Update skills section with latest technologies

Priority 2 (This Month):
□ Add relevant certifications
□ Document open source contributions
```

**Features:**
- 🤖 Powered by Claude Opus 5.5
- 📊 Structured analysis
- 🎯 Actionable recommendations
- 🚀 Career path suggestions

---

## 🔄 Data Flow Diagram

```
User Uploads CV (PDF/DOCX)
        │
        ▼
Document Parsing
(PyPDF / python-docx)
        │
        ▼
AI Agent Extraction
(Claude with Tools)
        │
        ├─ validate_email
        ├─ validate_phone
        ├─ validate_names
        └─ extract_skills
        │
        ▼
Section Detection
([Experience], [Skills], [Education])
        │
        ▼
Chunking with Headers
(500 chars with 100-char overlap)
        │
        ▼
Embedding Generation
(sentence-transformers → 384-dim)
        │
        ▼
FAISS Index Creation
(Fast similarity search)
        │
        ▼
State Stored in cv_state{}
        │
        ├─ cv_text
        ├─ cv_data
        ├─ vector_store
        └─ query_engine
        │
        ▼
Ready for:
├─ Q&A Queries
├─ Professional Critique
└─ Data Inspection
```

## 💾 File Storage

```
cv-processor/
├── app.py                    # Main Gradio app
├── cv_store/                 # Vector store (created after upload)
│   ├── index.faiss          # FAISS embeddings
│   ├── chunks.json          # Text chunks with headers
│   └── metadata.json        # Metadata
├── resume_extracted.json    # Extracted structured data
└── ...other files...
```

## 🛠️ Configuration

### Change LLM Model
In `query_engine.py`, modify:
```python
model="claude-opus-5-5"  # Or claude-sonnet-5-5
```

### Change Embedding Model
In `vector_store.py`, modify:
```python
self.model = SentenceTransformer("all-MiniLM-L6-v2")
# Options:
# - "all-MiniLM-L6-v2" (default, fast)
# - "all-mpnet-base-v2" (better quality)
# - "paraphrase-MiniLM-L6-v2"
```

### Change Vector Store Directory
In `app.py`, modify:
```python
cv_state["vector_store"] = VectorStore(store_path="custom_store")
```

## 🔍 Debugging & Inspection

### View Stored Chunks
```bash
python inspect_vector_store.py
```

### View Specific Chunk
```bash
python inspect_vector_store.py --chunk 2
```

### Check Extracted Data
Look for `resume_extracted.json` in the project directory.

## 🚨 Troubleshooting

### "Port 7860 is already in use"
```bash
# Kill the process or use different port
python app.py --server-name 127.0.0.1 --server-port 7861
```

### "FAISS index error"
```bash
# Delete the vector store and re-upload
rm -r cv_store/
# Then upload again in the UI
```

### "Extraction failed"
- Ensure API key is set: `$env:ANTHROPIC_API_KEY="..."`
- Check file format (PDF, DOCX, DOC only)
- Try a different CV file

### "No chunks found"
- Ensure the file uploaded successfully
- Check that it's not empty
- Try processing again

## 📱 Browser Compatibility

✅ Chrome/Chromium
✅ Firefox
✅ Safari
✅ Edge
✅ Mobile browsers (responsive)

## 🔒 Privacy & Security

✅ All processing is local
✅ No data stored on external servers
✅ FAISS index stored locally
✅ Vector store can be deleted anytime
✅ Only communication: Claude API (via your API key)

## 📊 UI Features

### Real-time Status Updates
- Shows processing status as it happens
- Error messages are clear and actionable
- Success indicators with emoji

### Responsive Design
- Mobile-friendly interface
- Adapts to different screen sizes
- Touch-friendly buttons

### Examples & Guidance
- Pre-written example questions
- Clear instructions for each tab
- Helpful documentation in UI

## 🎓 Learning Resources

For more details, see:
- `README.md` - Main documentation
- `VECTOR_DB_STRUCTURE.md` - How data is stored
- `QUICK_START.md` - Quick start guide (عربي + עברית)

---

**🚀 Ready to use!** 

Upload a CV and start exploring! 📄✨
