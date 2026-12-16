# CV Assistant Dashboard - Setup & Usage Guide

## 📋 System Overview

The CV Assistant is a complete system with three components:

1. **Dashboard UI** - Interactive web interface for uploading CVs and asking questions
2. **Flask API Backend** - REST API that processes uploads and answers queries
3. **AI Processing** - Extraction agent and RAG system for intelligent analysis

```
┌──────────────────────┐
│   Dashboard (HTML)   │  🌐 Browser interface
│  - File upload       │
│  - Display CV data   │
│  - Chat interface    │
└──────────┬───────────┘
           │
           │ HTTP/CORS
           │
┌──────────▼───────────┐
│   Flask API Server   │  🚀 http://localhost:5000
│  - File processing   │
│  - RAG queries       │
│  - Data extraction   │
└──────────┬───────────┘
           │
           │ Uses
           │
   ┌───────┴──────┬────────────┐
   │              │            │
 ┌─▼──┐      ┌────▼───┐  ┌────▼────┐
 │LLM │      │ Agent  │  │ Vector  │
 │API │      │Extract │  │ Store   │
 └────┘      └────────┘  └─────────┘
```

---

## ⚙️ Installation

### Prerequisites
- Python 3.9+
- An Anthropic API key (get it from [console.anthropic.com](https://console.anthropic.com))

### Step 1: Clone/Download the Project
```bash
# Navigate to your project directory
cd cv-processor
```

### Step 2: Set Environment Variable
You need to set your Anthropic API key. This is **required** for the system to work.

**On Windows (Command Prompt):**
```bash
set ANTHROPIC_API_KEY=sk-ant-xxx...
```

**On Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="sk-ant-xxx..."
```

**On macOS/Linux:**
```bash
export ANTHROPIC_API_KEY="sk-ant-xxx..."
```

Or create a `.env` file in the project root:
```
ANTHROPIC_API_KEY=sk-ant-xxx...
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

This installs:
- Flask & Flask-CORS (backend server)
- Anthropic SDK (AI processing)
- Sentence Transformers (embeddings)
- FAISS (vector search)
- PyPDF & python-docx (file parsing)
- And more...

---

## 🚀 Starting the System

### Quick Start (3 steps)

#### 1. Start the Backend Server
**On Windows:**
```bash
run_api.bat
```

**On macOS/Linux:**
```bash
bash run_api.sh
```

Or manually:
```bash
cd src/api
python app.py
```

You should see:
```
🚀 Starting CV Assistant API...
📁 Upload folder: /tmp/...
📦 Max file size: 50 MB
🌐 Server running on http://localhost:5000
📚 Available endpoints:
   POST /api/upload - Upload and process CV
   GET  /api/cv - Get current CV data
   POST /api/ask - Ask a question about CV
   POST /api/clear - Clear CV
   GET  /api/health - Health check
```

#### 2. Open the Dashboard
The dashboard is an interactive HTML artifact. You can access it by:
- Visiting the artifact URL provided
- Or opening it locally in your browser
- The dashboard will connect to `http://localhost:5000`

#### 3. Upload Your CV
1. Click "📤 Upload Resume" on the dashboard
2. Select a PDF, DOCX, or DOC file
3. Wait for processing (you'll see extraction results)
4. Start asking questions!

---

## 💬 Using the Dashboard

### Upload a CV
1. **Click the upload area** or drag & drop a file
2. **Wait for processing** - the AI will:
   - Parse your CV file
   - Extract: Name, Email, Phone, Skills
   - Create vector embeddings for semantic search
   - Store data in the vector database
3. **See your data** displayed in the left panel

### Ask Questions
Once a CV is uploaded, you can ask questions like:
- "What programming languages does this person know?"
- "How many years of experience do they have?"
- "What companies have they worked at?"
- "What are the key technical skills?"
- "Tell me about their education"
- Any custom question about the CV content

### How It Works
1. Your question is sent to the backend
2. The system finds relevant CV sections using semantic search
3. AI analyzes the relevant sections
4. Answer is returned with source citations
5. You see: **Answer** + **Sources** with confidence scores

---

## 📚 API Endpoints Reference

All endpoints are at `http://localhost:5000/api/`

### Upload CV
```
POST /api/upload
```
Upload a CV file for processing.

**Example:**
```bash
curl -X POST -F "file=@resume.pdf" http://localhost:5000/api/upload
```

**Response:**
```json
{
  "success": true,
  "data": {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "skills": [{"name": "Python", "proficiency": "Expert"}]
  }
}
```

### Ask Question
```
POST /api/ask
```
Ask a question about the uploaded CV.

**Example:**
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"question": "What skills does this person have?"}' \
  http://localhost:5000/api/ask
```

**Response:**
```json
{
  "success": true,
  "question": "What skills does this person have?",
  "answer": "Based on the resume, the candidate has expertise in Python, React, AWS...",
  "sources": [
    {
      "text": "[Skills] Python, JavaScript, React, AWS...",
      "confidence": 95.3
    }
  ]
}
```

### Get Current CV
```
GET /api/cv
```
Retrieve data from the currently loaded CV.

---

## 🧪 Testing

### Test Files
Create a sample CV to test:

**sample_cv.txt** (as plain text):
```
JOHN DOE
john.doe@example.com
(555) 123-4567

PROFESSIONAL SUMMARY
Senior software engineer with 7 years of experience in full-stack development.

TECHNICAL SKILLS
Languages: Python, JavaScript, Go, TypeScript
Frontend: React, Vue.js, Tailwind CSS
Backend: Node.js, Django, FastAPI, Express
Cloud: AWS, Docker, Kubernetes, CI/CD
Databases: PostgreSQL, MongoDB, Redis

WORK EXPERIENCE
Senior Engineer - TechCorp (2020-2023)
- Led team of 5 engineers
- Built microservices using Python and Go
- Implemented CI/CD pipeline

Software Engineer - StartupXYZ (2018-2020)
- Full-stack development with React and Node.js
- Deployed on AWS infrastructure

EDUCATION
BS Computer Science - University (2016)
```

Then test by:
1. Convert to PDF or DOCX
2. Upload through dashboard
3. Ask questions

### Expected Results
✅ File uploads successfully  
✅ CV data extracted correctly  
✅ Questions answered with sources  
✅ Confidence scores shown  

---

## ⚡ Performance Tips

### First Run
The first query will be slower because:
- LLM loads into memory (~2-5 seconds)
- Embeddings model downloads (~10-20 seconds)
- Vector index is built

Subsequent queries are **fast** (1-2 seconds)

### Optimize for Speed
1. **Use GPU** (if available):
   - CUDA will make embeddings ~10x faster
   - Set in `config.py`

2. **Smaller CVs** process faster
   - Keep to 1-2 pages for best performance

3. **Keep server running**
   - Don't restart between questions
   - Models stay in memory

---

## 🔧 Troubleshooting

### "ANTHROPIC_API_KEY not set"
**Problem:** You see this warning in the terminal.

**Solution:**
1. Get your API key from [console.anthropic.com](https://console.anthropic.com)
2. Set the environment variable (see Installation step 2)
3. Restart the Flask server

### Dashboard shows "API not responding"
**Problem:** Dashboard can't connect to backend.

**Solution:**
1. Check Flask server is running: `http://localhost:5000/api/health`
2. Verify API URL in dashboard (should be `http://localhost:5000/api`)
3. Check no other service is using port 5000
4. Restart Flask server

### Upload fails with file error
**Problem:** "File type not allowed"

**Solution:**
- Use PDF, DOCX, or DOC files
- Max size is 50MB
- Try converting to PDF if in another format

### Empty CV results
**Problem:** Extraction returns empty fields.

**Solution:**
- Check CV has proper formatting
- Use clear section headers (SKILLS, EXPERIENCE, etc)
- System searches entire document
- Some fields like email/phone are optional

### Slow embeddings
**Problem:** Takes a long time to process CV.

**Solution:**
- First run is slow (models download)
- Subsequent runs are cached and faster
- Very large PDFs may be slow
- If urgent, use a GPU

---

## 🎯 Example Workflow

### Complete Example

1. **Start the backend:**
   ```bash
   run_api.bat
   ```

2. **Open the dashboard** in a web browser

3. **Upload your CV:**
   - Click upload area
   - Select `my_resume.pdf`
   - Wait for "✅ Resume processed successfully!"

4. **See your data displayed:**
   ```
   Name: John Doe
   Email: john@example.com
   Phone: (555) 123-4567
   Skills: Python, React, AWS, Docker, ...
   ```

5. **Ask a question:**
   - Type: "What is your experience with cloud platforms?"
   - See answer with sources

6. **Ask another question:**
   - Type: "What frontend frameworks do you know?"
   - Continue the conversation

---

## 📂 Project Structure

```
cv-processor/
├── src/
│   ├── api/              🌐 API Backend
│   │   ├── app.py
│   │   └── __init__.py
│   ├── agent/            🤖 AI Agent
│   │   └── extraction_agent.py
│   ├── rag/              🔍 RAG System
│   │   ├── query_engine.py
│   │   └── vector_store.py
│   ├── ui/               🎨 UI Interfaces
│   │   ├── cli.py
│   │   ├── gradio_app.py
│   │   └── streamlit_app.py
│   └── utils/            🛠️ Utilities
│       ├── config.py
│       ├── data_models.py
│       ├── document_loader.py
│       └── __init__.py
├── requirements.txt      📦 Dependencies
├── setup.py             🚀 Installation
├── run_api.bat          ⚡ Windows starter
├── run_api.sh           ⚡ Linux/Mac starter
├── API_GUIDE.md         📖 API documentation
└── DASHBOARD_SETUP.md   📖 This file
```

---

## 🔐 Security Notes

### Local Processing
- All processing happens locally on your machine
- No data is sent to external servers (except Anthropic API)
- CVs are only stored in memory
- Files are deleted after processing

### API Security
For production use:
- Add authentication (API keys, OAuth)
- Use HTTPS (SSL/TLS)
- Rate limiting
- Input validation
- Proper logging

---

## 📞 Support

### Common Issues

| Issue | Solution |
|-------|----------|
| "No module named 'anthropic'" | Run `pip install -r requirements.txt` |
| Dashboard won't connect | Check Flask is running on port 5000 |
| Upload fails | Use PDF/DOCX format, check file size < 50MB |
| API key error | Set ANTHROPIC_API_KEY environment variable |
| Slow first query | First run loads models, subsequent runs are fast |

### Getting Help
- Check API_GUIDE.md for detailed API documentation
- Review error messages in Flask terminal
- Verify all dependencies are installed
- Check API health: `curl http://localhost:5000/api/health`

---

## 🚀 Next Steps

After getting familiar with the system:

1. **Customize prompts** in `src/utils/config.py`
2. **Add more tools** to extraction agent
3. **Deploy the API** using Gunicorn or Docker
4. **Connect to external database** instead of memory
5. **Add authentication** for multi-user access
6. **Use better embeddings** (BGE-Large for 1024-dim)

---

## 📊 System Specifications

| Component | Technology | Purpose |
|-----------|-----------|---------|
| LLM | Claude Opus 5.5 | Understanding and answering |
| Embeddings | all-MiniLM-L6-v2 | Semantic search (384-dim) |
| Vector DB | FAISS | Local semantic search index |
| Backend | Flask | REST API server |
| File Parsing | PyPDF + python-docx | PDF/DOCX extraction |
| Data Model | Pydantic | Type validation |
| Frontend | HTML/JavaScript/CSS | Interactive UI |

---

## ✨ You're All Set!

Your CV Assistant is ready to use. Happy analyzing! 🎉

For more details, see:
- 📖 API_GUIDE.md - Complete API reference
- 🤖 src/utils/config.py - System configuration
- 🧠 src/agent/extraction_agent.py - How extraction works
