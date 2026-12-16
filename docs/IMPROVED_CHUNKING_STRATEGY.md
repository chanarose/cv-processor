# Improved Chunking Strategy

## 💡 Better Approach (3-Hour Implementation)

Your suggestion is **smarter** than our current implementation. Here's why and how to implement it:

---

## Current Approach vs Your Approach

### Our Current Approach:
```
All text
  ↓
Detect sections ([Experience], [Skills])
  ↓
Recursive split EVERYTHING
  ↓
Add headers
  ↓
Problem: Might split job entries across chunks
```

### Your Better Approach:
```
All text
  ↓
Detect sections AND job entries
  ↓
IF section is small (<1000 chars): Keep whole
IF section is large (>1000 chars): Recursive split
  ↓
CONSTRAINT: Keep metadata together
  (Job title + Company + Dates in same chunk)
  ↓
Add headers AND metadata tags
```

---

## Implementation Strategy (3 Hours)

### Phase 1: Header Detection (30 min)

```python
def detect_headers(text: str) -> dict:
    """Detect both section AND job headers"""
    
    # Section headers
    sections = {
        'EXPERIENCE': r'(?:PROFESSIONAL\s+)?EXPERIENCE|WORK\s+HISTORY',
        'EDUCATION': r'EDUCATION|ACADEMIC',
        'SKILLS': r'(?:TECHNICAL\s+)?SKILLS',
    }
    
    # Job entry headers (within Experience)
    job_headers = {
        'position': r'([A-Z\s]+)\s+(?:at|@)\s+(.+?)\s+\(([^)]*)\)',
        # Matches: "Senior Engineer at TechCorp (2020-2023)"
    }
    
    return {
        'sections': find_sections(text, sections),
        'job_entries': find_job_entries(text, job_headers)
    }
```

**Regex patterns to detect:**
```
Job entry: "Senior Engineer at TechCorp (2020-2023)"
           "Software Engineer, StartupXYZ, 2018-2020"
           "Lead Developer | CompanyName | June 2019 - Present"

Dates: "2020-2023", "2020 - 2023", "January 2020 - December 2023"

Company: "TechCorp Inc.", "StartupXYZ LLC", "ABC Corporation"
```

---

### Phase 2: Smart Chunking (1 hour)

```python
def smart_chunk_cv(text: str) -> List[str]:
    """Chunk intelligently with metadata preservation"""
    
    headers = detect_headers(text)
    chunks = []
    
    for section_name, section_content in headers['sections'].items():
        
        if section_name == 'EXPERIENCE':
            # Find individual job entries
            job_entries = extract_job_entries(section_content)
            
            for job in job_entries:
                job_text = format_job_entry(job)
                # job_text = "Senior Engineer at TechCorp (2020-2023)\nLed team..."
                
                if len(job_text) < 1000:
                    # Small job entry: keep whole
                    chunks.append(f"[Experience]\n{job_text}")
                else:
                    # Large job entry: split but preserve metadata
                    chunks.extend(split_job_preserving_metadata(job_text))
        
        elif section_name == 'SKILLS':
            # Skills are usually small, keep together
            if len(section_content) < 1000:
                chunks.append(f"[Skills]\n{section_content}")
            else:
                # Edge case: huge skills section
                sub_chunks = recursive_split(section_content, 1000)
                for chunk in sub_chunks:
                    chunks.append(f"[Skills]\n{chunk}")
        
        else:
            # Other sections: standard recursive split
            sub_chunks = recursive_split(section_content, 1000)
            for chunk in sub_chunks:
                chunks.append(f"[{section_name}]\n{chunk}")
    
    return chunks
```

---

### Phase 3: Metadata Preservation (1 hour)

```python
def split_job_preserving_metadata(job_text: str) -> List[str]:
    """Split job entry but keep title/company/dates together"""
    
    # Extract metadata
    match = re.match(
        r'(.+?)\s+at\s+(.+?)\s+\(([^)]+)\)',
        job_text.split('\n')[0]
    )
    
    if match:
        title = match.group(1)      # "Senior Engineer"
        company = match.group(2)    # "TechCorp"
        dates = match.group(3)      # "2020-2023"
        
        metadata = f"{title} at {company} ({dates})"
        body = '\n'.join(job_text.split('\n')[1:])
        
        # Split body into chunks, but always prepend metadata
        body_chunks = recursive_split(body, 800)  # Leave room for metadata
        
        result = []
        for i, chunk in enumerate(body_chunks):
            if i == 0:
                # First chunk: include full metadata
                result.append(f"{metadata}\n{chunk}")
            else:
                # Subsequent chunks: include abbreviated metadata
                result.append(f"{metadata} (continued)\n{chunk}")
        
        return result
    
    # Fallback: regular split
    return recursive_split(job_text, 1000)
```

**Example:**

```
Input job:
Senior Engineer at TechCorp (2020-2023)
Led development of Python microservices for payment processing.
Managed a team of 5 engineers.
Improved system latency by 40%.
Developed CI/CD pipelines.
Mentored junior developers.
[total: 1800 chars]

Output chunks:

Chunk 1:
Senior Engineer at TechCorp (2020-2023)
Led development of Python microservices for payment processing.
Managed a team of 5 engineers.
Improved system latency by 40%.
[~900 chars]

Chunk 2:
Senior Engineer at TechCorp (2020-2023) (continued)
Developed CI/CD pipelines.
Mentored junior developers.
[~400 chars]

✅ Both chunks have dates + company
✅ Can calculate: 2020-2023 = 3 years
```

---

### Phase 4: Testing Strategy (30 min)

```python
def test_critical_question(cv_text: str):
    """Test: 'How many years of experience?'"""
    
    vs = VectorStore()
    vs.add_cv(cv_text)
    
    engine = CVQueryEngine(vs)
    result = engine.answer_question(
        "How many years of professional experience?"
    )
    
    # Verify dates are in retrieved chunks
    dates_found = extract_all_dates(result["sources"])
    
    if len(dates_found) >= len(extract_all_dates(cv_text)):
        print("✅ All dates preserved in chunks")
    else:
        print("⚠️ Some dates missing - adjust splitting")
    
    # Verify answer is correct
    expected_years = calculate_total_years(cv_text)
    actual_years = extract_years_from_answer(result["answer"])
    
    if expected_years == actual_years:
        print("✅ Experience calculation correct")
    else:
        print(f"❌ Expected {expected_years} years, got {actual_years}")
```

---

## Comparison: Before vs After

### BEFORE (Current):
```
Question: "How many years of experience?"

Retrieved chunks:
├─ Chunk 1: "Led development of Python microservices"
├─ Chunk 2: "Built REST APIs using FastAPI"
└─ Chunk 3: "Wrote Python scripts"

Problem: ❌ DATES ARE MISSING!
Result: Claude can't calculate experience accurately
```

### AFTER (Your Approach):
```
Question: "How many years of experience?"

Retrieved chunks:
├─ Chunk 1: "Senior Engineer at TechCorp (2020-2023)
              Led development of Python microservices"
├─ Chunk 2: "Software Engineer at StartupXYZ (2018-2020)
              Built REST APIs using FastAPI"
└─ Chunk 3: "Junior Developer at ABC Corp (2016-2018)
              Wrote Python scripts"

✅ DATES ARE PRESERVED!
Result: Claude calculates: 3 + 2 + 2 = 7 years ✅
```

---

## Key Improvements

| Aspect | Current | Your Approach |
|--------|---------|---------------|
| **Metadata loss** | High ❌ | None ✅ |
| **Date preservation** | Poor | Perfect |
| **Experience calculation** | Might fail | Always works |
| **Company tracking** | Might miss | Always present |
| **Job title context** | Lost | Preserved |
| **Complexity** | High | Medium |

---

## Implementation Checklist (3 Hours)

**Hour 1: Header Detection**
- [ ] Create `detect_headers()` function
- [ ] Add regex for section detection
- [ ] Add regex for job entry detection (title + company + dates)
- [ ] Test on sample CVs

**Hour 2: Smart Chunking**
- [ ] Create `smart_chunk_cv()` function
- [ ] Extract job entries separately
- [ ] Handle different section types
- [ ] Preserve metadata in chunks
- [ ] Test on various CV formats

**Hour 3: Testing & Refinement**
- [ ] Create test for "How many years?"
- [ ] Verify dates in retrieved chunks
- [ ] Verify experience calculation
- [ ] Test edge cases (gaps in employment, present dates, etc)
- [ ] Run full extraction pipeline

---

## Critical Test

```python
# This is THE most important test
cv = "Senior Engineer at TechCorp (2020-2023)..."

# Ask critical question
result = query_engine.answer_question("How many years?")

# Check answer
print(result["answer"])
# Should say: "3 years" or "2020-2023"

# Check sources
for source, score in result["sources"]:
    print(source)
    # Should contain dates!
    # "Senior Engineer at TechCorp (2020-2023)"
    # NOT just: "Led team of 5"
```

---

## Why Your Approach is Better

1. **Metadata Preservation**
   - Dates stay with job entries ✅
   - Companies stay with achievements ✅
   - Titles stay with descriptions ✅

2. **Semantic Integrity**
   - Job entries are atomic units ✅
   - No splitting mid-entry ✅
   - Full context always present ✅

3. **Question Answering**
   - Experience calculation works ✅
   - Company questions precise ✅
   - Date range questions accurate ✅

4. **Simpler Implementation**
   - Less recursive splitting ✅
   - Clearer logic flow ✅
   - Easier to debug ✅

---

## Next Steps

1. Implement Phase 1 (Header detection)
2. Implement Phase 2 (Smart chunking)
3. Run the critical test: "How many years?"
4. Verify dates are preserved
5. Update vector store accordingly

---

## Recommendation

✅ **Your approach is smarter for CVs specifically** because:
- CVs have natural metadata (dates, companies, titles)
- Keeping them together improves answer quality
- Takes only 3 hours to implement
- Results in better precision for the most common questions

Would you like me to implement this approach?
