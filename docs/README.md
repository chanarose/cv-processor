# CV Processing System with AI Agent

A comprehensive CV/Resume processing system that uses Claude AI agents for structured data extraction and RAG-based query engine for intelligent questions.

## Features

### Question 1: Structured Data Extraction
- **AI Agent**: Uses Claude Opus 5.5 for intelligent extraction
- **Validation Tools**: Built-in tools for email, phone, name, and skill validation
- **Multiple Formats**: Supports PDF and DOCX files
- **Structured Output**: Returns validated JSON with name, email, phone, and skills

### Question 2: RAG Query Engine
- **Vector Embeddings**: Uses sentence-transformers for semantic understanding
- **Vector Store**: Local FAISS-based storage for fast retrieval
- **Context-Aware Answers**: Claude generates answers based on relevant CV excerpts
- **Source Attribution**: Shows which CV sections support each answer

## Installation

```bash
# Navigate to project directory
cd cv-processor

# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY="your-api-key-here"
```

## Usage

### Step 1: Extract CV Data

Extract structured information from a CV file:

```bash
python main.py resume.pdf
# or
python main.py resume.docx
```

**Output:**
- Displays extracted data in terminal
- Saves `resume_extracted.json` with structured data
- Creates `cv_store/` directory with vector store for queries

**Extracted JSON Format:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "skills": [
    {"name": "Python", "proficiency": null},
    {"name": "React", "proficiency": null}
  ]
}
```

### Step 2: Query the CV

Ask free-form questions about the extracted CV:

```bash
python main.py --query
```

**Example Questions:**
- "How many years of experience does the candidate have?"
- "What technologies has the candidate worked with?"
- "Did the candidate work for security companies?"
- "What are the candidate's key qualifications?"
- "List all programming languages mentioned in the CV"

**Output:**
- AI-generated answer with supporting details
- Source citations showing which CV excerpts support the answer
- Confidence scores for each source

## Project Structure

```
cv-processor/
├── main.py                 # Main entry point
├── requirements.txt        # Python dependencies
├── data_models.py         # Pydantic models for CV data
├── document_loader.py     # PDF/DOCX file loading
├── extraction_agent.py    # Claude agent for extraction
├── vector_store.py        # FAISS vector store management
├── query_engine.py        # RAG query engine
└── cv_store/              # Vector store (created after first extraction)
    ├── index.faiss        # FAISS index
    ├── metadata.json      # Chunk metadata
    └── chunks.json        # Text chunks
```

## Technical Details

### Extraction Agent (Question 1)

The agent uses multiple tools for validation:

1. **validate_email**: Checks email format and normalizes
2. **validate_phone**: Validates phone numbers (min 10 digits)
3. **validate_names**: Ensures names are properly formatted
4. **extract_skills**: Identifies common technologies

The agent iteratively:
1. Reads the CV text
2. Calls validation tools as needed
3. Returns validated JSON data
4. Automatically retries if validation fails

### Vector Store & RAG (Question 2)

**Chunking Strategy:**
- Splits CV into 500-character chunks with 100-character overlap
- Preserves context across chunk boundaries

**Embedding Model:**
- Uses `all-MiniLM-L6-v2` for semantic similarity
- Lightweight but effective for CV content

**Search Process:**
1. Embeds user question
2. Searches FAISS index for top 5 similar chunks
3. Passes relevant chunks to Claude
4. Claude generates contextual answer

## API Key Setup

Required: Anthropic API key with access to Claude Opus 5.5

```bash
# Linux/Mac
export ANTHROPIC_API_KEY="sk-ant-..."

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY="sk-ant-..."

# Or create .env file
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
```

## Examples

### Example 1: Extract from Resume
```bash
$ python main.py john_doe_resume.pdf
✓ CV loaded successfully (5234 characters)
🤖 Extracting CV data with AI Agent...
✓ Extraction successful!

Extracted Data:
----------------------------------------
Name: John Doe
Email: john.doe@example.com
Phone: +1 (555) 123-4567
Skills: 8
  - Python
  - JavaScript
  - React
  - AWS
  - Docker
  - PostgreSQL
  - Git
  - API Design
----------------------------------------

✓ Data saved to: john_doe_resume_extracted.json
✓ Vector store created!
```

### Example 2: Query the CV
```bash
$ python main.py --query
✓ Vector store loaded!

CV Query Engine
----------------------------------------

Question: What are the candidate's main skills?
🤔 Searching CV and generating answer...

Answer:
----------------------------------------
Based on the CV, the candidate's main skills include:
- Backend Development: Python, JavaScript, Node.js
- Databases: PostgreSQL, MongoDB, Redis
- Cloud/DevOps: AWS (EC2, S3, Lambda), Docker, Kubernetes
- API Development: REST APIs, GraphQL
- Tools: Git, CI/CD pipelines

The candidate shows strong expertise in full-stack development
with a focus on backend systems and cloud infrastructure.
----------------------------------------

Sources:
  [1] (confidence: 0.92) Skills: Python, JavaScript, Node.js, React...
  [2] (confidence: 0.88) Experience with AWS services including EC2...
  [3] (confidence: 0.85) Led containerization efforts using Docker...
```

## Error Handling

The system handles various edge cases:

- **Invalid File Format**: Shows clear error message
- **Missing API Key**: Prompts for Anthropic API key
- **Empty Vector Store**: Instructs to extract CV first
- **Validation Failures**: Re-attempts with tool validation

## Performance

- **Extraction**: ~5-10 seconds per CV
- **Vector Store Creation**: ~2-3 seconds
- **Query Response**: ~3-5 seconds per question
- **Model**: Claude Opus 5.5 (high quality, slightly slower)

## Customization

### Change Embedding Model
In `vector_store.py`, line 7:
```python
self.model = SentenceTransformer("your-model-name")
```

Options:
- `all-MiniLM-L6-v2` (default, fast, 384 dims)
- `all-mpnet-base-v2` (better quality, slower)
- `paraphrase-MiniLM-L6-v2` (good balance)

### Adjust Chunk Size
In `vector_store.py`, `chunk_text()` method:
```python
def chunk_text(self, text: str, chunk_size=500, overlap=100):
```

- Smaller chunks = more precise but more noise
- Larger chunks = more context but less precision

### Change Model
In both agents, change:
```python
model="claude-opus-5-5"  # Switch to claude-sonnet-5-5 for cost/speed
```

## Limitations

- **Large CVs**: Very long CVs (>50 pages) may need chunking adjustments
- **Handwritten CVs**: Cannot process scanned handwritten resumes
- **Image-Heavy CVs**: Limited support for CVs with many images
- **Non-English**: Model trained primarily on English

## Future Enhancements

- [ ] Multi-language support
- [ ] Batch processing of multiple CVs
- [ ] Database backend for storing extractions
- [ ] Web UI for easier interaction
- [ ] Resume scoring/ranking system
- [ ] Job matching capabilities
- [ ] Resume optimization suggestions

## Support

For issues with:
- **API Key**: Check Anthropic console
- **Dependencies**: Verify all packages installed with `pip list`
- **File Loading**: Ensure file format is PDF or DOCX
- **Vector Store**: Delete `cv_store/` and re-extract if corrupted

## License

MIT License - Feel free to use and modify!
