# Section Handling Guide

## Problem: Information in Wrong Section

### Scenario

A CV might have information in unexpected locations:

```
PERSONAL DETAILS
Name: John Doe
Email: john@example.com
Phone: +1234567890

PROFESSIONAL EXPERIENCE
...

SKILLS
Python, React, AWS
```

Or:

```
HEADER
John Doe | john@example.com | +1234567890

RESUME
...

SKILLS IN EXPERIENCE DESCRIPTIONS
"Used Python and React in..."
"Managed AWS infrastructure..."
```

---

## ✅ How the System Handles It

### 1. **AI Agent Searches Entire Document**

The extraction agent doesn't search only specific sections:

```python
# ✅ CORRECT: Searches ENTIRE CV text
"Extract the following information from the CV..."
# No section filtering - searches everything

# ❌ WRONG: Would only search one section
# "Extract from SKILLS section only..."
```

**Benefit:** Information found anywhere in the document

**Prompt includes:**
```
⚠️ IMPORTANT: Information may appear in DIFFERENT sections
- Email might be in: Contact Info, Header, Footer, Conclusion
- Phone might be in: Any section
- Skills might be scattered: Job descriptions, Projects
- Names might be in: Header, Objective, any location
```

---

### 2. **AI Model Context Understanding**

Claude Opus 5.5 understands context:

```
Example 1:
"Contact me at john@example.com"  → Recognizes email
"Email: john@example.com"         → Recognizes email
"John's email is john@example.com" → Recognizes email

Example 2:
Phone number formats:
"+1-234-567-8900"  → Recognized
"(555) 123-4567"   → Recognized
"555.123.4567"     → Recognized
"555-123-4567"     → Recognized
"555 123 4567"     → Recognized
```

---

### 3. **Fallback Strategy**

If information not found in primary location:

```python
# If email not in "Contact Info" section
# → Search other sections
# → Search document footer
# → Search header
# → Return null if not found anywhere
```

---

## 🔍 Search Strategy

### **Email Search:**
```
Priority:
1. Contact Information section
2. Header/Personal Info
3. Email pattern anywhere in text
4. Conclusion/Footer
5. Anywhere else
```

**Pattern used:**
```regex
[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}
```

### **Phone Search:**
```
Priority:
1. Contact Information section
2. Header/Personal Info
3. Phone pattern anywhere in text
4. Conclusion/Footer
5. Anywhere else
```

**Patterns recognized:**
```
+1-234-567-8900
(555) 123-4567
555.123.4567
555-123-4567
555 123 4567
+15551234567
```

### **Skills Search:**
```
Priority:
1. Skills section
2. Job description sections
3. Technical keywords anywhere
4. Project descriptions
5. Entire document scan
```

---

## 📝 Examples

### Example 1: Unusual CV Format

**Input:**
```
=== JOHN DOE ===
john@example.com
+1-555-999-7777

WORK HISTORY
Senior Developer, TechCorp
- Python, React, AWS
- Kubernetes, Docker

EDUCATION
BS Computer Science
```

**Output:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "phone": "+15559997777",
  "skills": ["Python", "React", "AWS", "Kubernetes", "Docker"]
}
```

✅ **Email in header** - Found
✅ **Phone in header** - Found
✅ **Skills scattered in job descriptions** - Found

---

### Example 2: Mixed Sections

**Input:**
```
OVERVIEW
I am John Doe, available at john@example.com

EXPERIENCE
Developed using Python and JavaScript
Managed AWS cloud infrastructure
Contact: +1-555-123-4567

TECHNICAL SKILLS
Database: PostgreSQL, MongoDB
Languages: Python, Go, Rust
```

**Output:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "phone": "+15551234567",
  "skills": ["Python", "JavaScript", "AWS", "PostgreSQL", "MongoDB", "Go", "Rust"]
}
```

✅ **Email in overview** - Found
✅ **Phone in experience section** - Found
✅ **Skills in multiple sections** - All found

---

### Example 3: No Contact Section

**Input:**
```
RESUME - JANE SMITH

WORK EXPERIENCE
Senior Engineer at MegaCorp
Developed REST APIs using Python
Managed microservices with Kubernetes

PROJECTS
Created ML model using TensorFlow
Deployed to AWS Lambda

EDUCATION
MS Computer Science
```

**Output:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": null,
  "phone": null,
  "skills": ["Python", "REST APIs", "Kubernetes", "TensorFlow", "AWS"]
}
```

⚠️ **Email not found** - null
⚠️ **Phone not found** - null
✅ **Skills from multiple sections** - Found

---

## ⚙️ Implementation Details

### Enhanced Prompt

The extraction agent uses an enhanced prompt:

```
⚠️ IMPORTANT: Information may appear in DIFFERENT sections
- Email might be in: Contact Info, Header, Footer, Conclusion
- Phone might be in: Any section
- Skills might be scattered: Job descriptions, Projects
- Names might be in: Header, Objective, any location

🔍 SEARCH RULES:
- Look for email patterns ANYWHERE: xxx@xxx.xxx format
- Look for phone patterns ANYWHERE: Multiple formats supported
- Extract from: ENTIRE document, all sections
```

### Code Changes

**File:** `src/agent/extraction_agent.py`

```python
# AI Agent with improved prompt
messages = [
    {
        "role": "user",
        "content": f"""
Extract from CV. Search THOROUGHLY in ALL sections.

⚠️ Information may appear in DIFFERENT sections:
- Email: Contact Info, Header, Footer, Conclusion
- Phone: Any section
- Skills: Scattered throughout, Job descriptions
- Names: Header, Objective, any location

🔍 SEARCH ENTIRE DOCUMENT before returning null
...
```

---

## 🎯 Best Practices

### For Users:
1. **Any CV format works**
   - Standard format ✅
   - Non-standard format ✅
   - Mixed sections ✅

2. **Information location doesn't matter**
   - Email in contact section ✅
   - Email in header ✅
   - Email in footer ✅
   - Email anywhere ✅

3. **Multiple instances**
   - Multiple emails: Primary work email used
   - Multiple phones: Primary business number used
   - Multiple skills: All captured

### For Developers:
1. **Don't restrict section search**
   - Search entire document
   - Don't filter by section
   - Use pattern matching

2. **Handle format variations**
   - Different delimiters
   - Different spacing
   - Different case

3. **Use AI context**
   - Claude understands variations
   - Relies on semantic meaning
   - Not literal section names

---

## ✨ What Gets Extracted

| Field | Search Scope | Behavior |
|-------|--------------|----------|
| **Email** | Entire document | Found anywhere → extracted |
| **Phone** | Entire document | Found anywhere → extracted |
| **Names** | Entire document | Found anywhere → extracted |
| **Skills** | Entire document | All mentions → collected |

---

## 🔄 Real-World Scenarios

### Scenario 1: European CV Format
```
PERSÖNLICHE DATEN
Name: Klaus Mueller
Email: klaus@example.de
Telefon: +49 (555) 123-4567

BERUFSERFAHRUNG
...
```

✅ **Still works** - Pattern matching finds all info

---

### Scenario 2: One-Page Resume
```
JOHN DOE | john@example.com | +1-555-123-4567

EXPERIENCE & SKILLS
- 5 years Python development
- React, AWS, Docker expertise
- Led team of 8 engineers
```

✅ **Still works** - Everything in one section

---

### Scenario 3: CV with Footnote
```
PROFESSIONAL HISTORY
...

For inquiries, contact John Doe at john@example.com
or call +1-555-123-4567
```

✅ **Still works** - Finds contact info in footer

---

## 📊 Confidence Scores

The system tracks extraction confidence:

```json
{
  "extraction_confidence": 0.95,
  "missing_fields": []
}
```

**High confidence (0.9+):**
- All information found
- Clear formats
- Standard locations

**Medium confidence (0.7-0.9):**
- Some information missing
- Non-standard format
- Partial extraction

**Low confidence (<0.7):**
- Much missing
- Unusual format
- Poor quality CV

---

## 🚨 When Search Still Fails

**Reasons information might not be extracted:**

1. **Image-only CV** - Text not extractable
2. **Heavily formatted PDF** - Text extraction failed
3. **Non-Latin characters** - Limited support
4. **Intentionally hidden** - Whitespace text
5. **Non-English CV** - May not detect all formats

**Solution:** Manual review and input

---

## Summary

| Situation | Result |
|-----------|--------|
| Info in expected section | ✅ Extracted |
| Info in unexpected section | ✅ Extracted |
| Info scattered across sections | ✅ Extracted |
| Info not in CV | ✅ Returns null (not error) |
| Unusual format | ✅ Extracted |
| Multiple instances | ✅ Primary one extracted |

**Key:** System searches ENTIRE document, not specific sections.

---

## Questions?

Refer to:
- `src/agent/extraction_agent.py` - Search logic
- `docs/MISSING_DATA_HANDLING.md` - Fallback handling
- `docs/README.md` - General guide
