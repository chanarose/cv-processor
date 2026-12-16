# CV Assistant - Quick Start (5 minutes)

## In 3 Commands

```bash
# 1. Set your API key
set ANTHROPIC_API_KEY=sk-ant-...

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the backend
run_api.bat
```

You'll see:
```
🚀 Starting CV Assistant API...
🌐 Server running on http://localhost:5000
```

## In Your Browser

1. Open the **Dashboard HTML artifact** (from the AI response above)
2. Click **📤 Upload Resume**
3. Select your CV file (PDF, DOCX, or DOC)
4. Watch it extract your data! ✨
5. Start asking questions about your CV

## What It Does

| Step | What Happens | Time |
|------|--------------|------|
| Upload | Extracts: name, email, phone, skills | ~3-5s |
| Index | Creates searchable vector database | ~1-2s |
| Question | Semantic search + AI analysis | ~2-3s first time, ~1s after |
| Answer | Shows answer + source citations | Real-time |

## Example Questions

- "What programming languages do I know?"
- "How many years of experience do I have?"
- "What companies have I worked for?"
- "Tell me about my education"
- "What are my top skills?"

## Documentation

- 📖 **DASHBOARD_SETUP.md** - Complete setup guide
- 📖 **API_GUIDE.md** - Detailed API reference
- 🤖 **src/utils/config.py** - Configuration options

## Troubleshooting

| Problem | Fix |
|---------|-----|
| "API not responding" | Make sure Flask is running: `run_api.bat` |
| "No module" error | Run `pip install -r requirements.txt` |
| "API key" error | Set ANTHROPIC_API_KEY env var |
| "File too large" | Max size is 50MB |

## Supported Formats

✅ PDF  
✅ DOCX (Word)  
✅ DOC (Word)  

## System Requirements

- Python 3.9+
- 2GB RAM minimum (4GB recommended)
- Internet (for downloading models on first run)
- Anthropic API key

## That's It!

Your CV Assistant is ready. The backend handles:
- 🤖 AI-powered CV parsing with tool use
- 🔍 Semantic search using embeddings
- 💬 RAG-based Q&A with source attribution
- 📊 All local processing, no data leaves your machine

Happy analyzing! 🎉
