# CV Assistant API Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variable
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

### 3. Run the Backend Server
```bash
cd src/api
python app.py
```

The API will start at `http://localhost:5000`

## API Endpoints

### Health Check
```
GET /api/health
```
Returns the health status and whether a CV is currently loaded.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-12-16T08:10:00.000000",
  "cv_loaded": false
}
```

---

### Upload CV
```
POST /api/upload
Content-Type: multipart/form-data
```
Upload a CV file (PDF, DOCX, or DOC) for processing.

**Request:**
- `file` (multipart): CV file to upload

**Response:**
```json
{
  "success": true,
  "message": "CV uploaded and processed successfully",
  "data": {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "skills": [
      {"name": "Python", "proficiency": "Expert"},
      {"name": "React", "proficiency": "Advanced"}
    ],
    "uploaded_at": "2026-12-16T08:10:00.000000",
    "filename": "resume.pdf"
  }
}
```

**Error Response:**
```json
{
  "error": "File type not allowed. Supported: pdf, docx, doc"
}
```

---

### Get Current CV
```
GET /api/cv
```
Retrieve the data from the currently loaded CV.

**Response:**
```json
{
  "success": true,
  "has_cv": true,
  "data": {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "skills": [...],
    "uploaded_at": "2026-12-16T08:10:00.000000",
    "filename": "resume.pdf"
  }
}
```

---

### Ask Question (RAG)
```
POST /api/ask
Content-Type: application/json
```
Ask a question about the uploaded CV using semantic search and RAG.

**Request:**
```json
{
  "question": "What programming languages does the candidate know?"
}
```

**Response:**
```json
{
  "success": true,
  "question": "What programming languages does the candidate know?",
  "answer": "Based on the resume, the candidate has expertise in Python, JavaScript, and Go. These are listed in the technical skills section and mentioned throughout their project work.",
  "sources": [
    {
      "text": "[Skills] Languages: Python, JavaScript, Go, Rust...",
      "confidence": 95.3
    },
    {
      "text": "[Experience] Built microservices in Go and Python...",
      "confidence": 87.6
    }
  ],
  "source_count": 2
}
```

---

### Clear CV
```
POST /api/clear
```
Clear the currently loaded CV from memory.

**Response:**
```json
{
  "success": true,
  "message": "CV cleared successfully"
}
```

---

## Usage Examples

### Using cURL
```bash
# Upload a CV
curl -X POST -F "file=@resume.pdf" http://localhost:5000/api/upload

# Ask a question
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"question": "How many years of experience does this person have?"}' \
  http://localhost:5000/api/ask

# Get current CV
curl http://localhost:5000/api/cv

# Health check
curl http://localhost:5000/api/health
```

### Using Python
```python
import requests

API_URL = "http://localhost:5000/api"

# Upload CV
files = {'file': open('resume.pdf', 'rb')}
response = requests.post(f"{API_URL}/upload", files=files)
print(response.json())

# Ask question
data = {"question": "What are the main skills?"}
response = requests.post(f"{API_URL}/ask", json=data)
print(response.json())
```

### Using JavaScript/Fetch
```javascript
const API_URL = 'http://localhost:5000/api';

// Upload CV
const formData = new FormData();
formData.append('file', fileInput.files[0]);
const uploadResponse = await fetch(`${API_URL}/upload`, {
  method: 'POST',
  body: formData
});
const uploadData = await uploadResponse.json();
console.log(uploadData);

// Ask question
const questionResponse = await fetch(`${API_URL}/ask`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ question: 'What technologies are used?' })
});
const questionData = await questionResponse.json();
console.log(questionData);
```

---

## Dashboard Integration

The dashboard (HTML artifact) is configured to connect to `http://localhost:5000/api`.

To use it:
1. Start the backend: `python src/api/app.py`
2. Open the HTML dashboard in a browser
3. Upload a CV file
4. Ask questions about the CV

---

## Configuration

### File Upload Limits
- Maximum file size: 50 MB
- Supported formats: PDF, DOCX, DOC

### Timeout Settings
- Document processing: 60 seconds
- API request: Default Flask timeout

### Vector Store
- Model: all-MiniLM-L6-v2 (384-dimensional embeddings)
- Index type: FAISS with L2 distance
- Top-K retrieval: 5 chunks by default

---

## Error Handling

### Common Errors

**413 Payload Too Large**
```json
{
  "error": "File too large",
  "max_size_mb": 50
}
```

**404 Endpoint Not Found**
```json
{
  "error": "Endpoint not found"
}
```

**No CV Loaded**
```json
{
  "error": "No CV uploaded. Please upload a CV first.",
  "has_cv": false
}
```

**Invalid Question**
```json
{
  "error": "Question not provided"
}
```

---

## Architecture

```
┌─────────────────┐
│   Dashboard UI  │  (HTML/JavaScript)
│  (Browser-side) │
└────────┬────────┘
         │
         │ HTTP/CORS
         │
┌────────▼────────┐
│  Flask API      │  (Python backend)
│ /api/upload     │
│ /api/ask        │
│ /api/cv         │
└────────┬────────┘
         │
    ┌────┴─────┬──────────┐
    │           │          │
┌───▼──┐  ┌────▼──┐  ┌───▼────┐
│ File │  │ Agent │  │ Vector  │
│Parse │  │Extract│  │ Store   │
└──────┘  └───────┘  └────────┘
```

---

## Running Behind a Proxy

To deploy the API behind a reverse proxy (Nginx, Apache):

1. Update Flask app to use `X-Forwarded-For` headers:
```python
from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
```

2. Update dashboard API URL to use the proxy URL

---

## Troubleshooting

### "ANTHROPIC_API_KEY not set" Warning
Ensure your API key is set:
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### CORS Issues
If you get CORS errors, check:
1. Flask CORS is properly initialized
2. Browser console shows error details
3. API URL in dashboard matches backend URL

### Upload Failures
- Check file format is PDF, DOCX, or DOC
- Verify file size is under 50MB
- Check API server logs for details

### Slow Responses
- First question may be slow (model initialization)
- Vector store creation takes time for large CVs
- Consider using GPU with CUDA for faster embeddings

---

## Production Deployment

For production use:
1. Use WSGI server (Gunicorn, uWSGI)
2. Enable SSL/TLS
3. Add authentication
4. Set appropriate logging
5. Use managed vector store (Weaviate, Pinecone)
6. Consider async task queue for large files

Example with Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 src.api.app:app
```
