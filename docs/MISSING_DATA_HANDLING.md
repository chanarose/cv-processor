# Missing Data Handling Guide

## Overview

CV Processor gracefully handles missing or incomplete data. The system is designed to extract whatever information is available without failing or throwing errors.

---

## How Missing Data is Handled

### 1. Email Address

**When Email is Missing:**
- ✅ System returns: `null` or empty string `""`
- ✅ Does NOT fail the extraction
- ✅ Other fields are still extracted

**When Email is Invalid:**
- ✅ Format validation fails
- ✅ Returns: `null`
- ✅ Continues with other fields

**Example:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": null,  // Not provided in CV
  "phone": "+1234567890",
  "skills": ["Python", "React"]
}
```

### 2. Phone Number

**When Phone is Missing:**
- ✅ System returns: `null` or empty string `""`
- ✅ Does NOT fail the extraction
- ✅ Other fields are still extracted

**When Phone is Invalid:**
- ✅ Format validation fails (must have 10+ digits)
- ✅ Returns: `null`
- ✅ Continues with other fields

**Example:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane@example.com",
  "phone": null,  // Not provided in CV
  "skills": ["Python", "AWS"]
}
```

### 3. Names (First Name & Last Name)

**When First Name is Missing:**
- ⚠️ Returns: `"Unknown"`
- ✅ Does NOT fail
- ⚠️ Consider this a data quality issue

**When Last Name is Missing:**
- ⚠️ Returns: `"Unknown"`
- ✅ Does NOT fail

**When Names are Too Short (<2 characters):**
- ⚠️ Returns: `"Unknown"`
- ✅ Does NOT fail

**Example:**
```json
{
  "first_name": "Unknown",  // Fallback
  "last_name": "Doe",
  "email": "john@example.com",
  "phone": null,
  "skills": []
}
```

### 4. Skills/Technologies

**When No Skills are Found:**
- ✅ System returns: `[]` (empty array)
- ✅ Does NOT fail the extraction
- ✅ Other fields are still extracted

**When Some Skills are Invalid:**
- ✅ Filters out empty/null skills
- ✅ Keeps valid skills
- ✅ Returns non-empty array

**Example:**
```json
{
  "first_name": "Mike",
  "last_name": "Johnson",
  "email": "mike@example.com",
  "phone": "+1234567890",
  "skills": []  // No technologies mentioned
}
```

---

## Code Implementation

### Validation Logic

**Email Validation:**
```python
def is_valid_email(email: str) -> bool:
    if not email:
        return False
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, email.lower()))
```

**Phone Validation:**
```python
def is_valid_phone(phone: str) -> bool:
    if not phone:
        return False
    phone_clean = re.sub(r'[^\d+]', '', phone)
    return len(phone_clean) >= 10
```

### Pydantic Model

```python
class CVData(BaseModel):
    first_name: str                 # Required
    last_name: str                  # Required
    email: Optional[str] = None     # Optional
    phone: Optional[str] = None     # Optional
    skills: List[Skill] = []        # Optional, defaults to []
```

### Extraction Agent

```python
def handle_missing_fields(cv_data_dict: dict) -> dict:
    # First name: Required, use "Unknown" if missing
    if not cv_data_dict.get("first_name"):
        cv_data_dict["first_name"] = "Unknown"
    
    # Email: Optional, use None if missing/invalid
    email = cv_data_dict.get("email", "")
    if not is_valid_email(email):
        cv_data_dict["email"] = None
    
    # Phone: Optional, use None if missing/invalid
    phone = cv_data_dict.get("phone", "")
    if not is_valid_phone(phone):
        cv_data_dict["phone"] = None
    
    # Skills: Optional, use empty list if missing
    if not cv_data_dict.get("skills"):
        cv_data_dict["skills"] = []
    
    return cv_data_dict
```

---

## User Interface Display

### CLI Output

**Complete CV:**
```
Extracted Data:
----------------------------------------
Name: John Doe
Email: john@example.com
Phone: +1-234-567-8900
Skills: 5
  - Python
  - React
  - AWS
  - Docker
  - PostgreSQL
----------------------------------------
```

**Partial CV (Missing Email & Skills):**
```
Extracted Data:
----------------------------------------
Name: Jane Smith
Email: ❌ Not found
Phone: +1-555-999-7777
Skills: 0
  ❌ No skills found
----------------------------------------
```

### JSON Output

**Complete:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "phone": "+1-234-567-8900",
  "skills": [
    {"name": "Python", "proficiency": "Expert"},
    {"name": "React", "proficiency": "Advanced"}
  ]
}
```

**Partial:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": null,
  "phone": "+1-555-999-7777",
  "skills": []
}
```

---

## Common Scenarios

### Scenario 1: Resume with No Contact Info

**Input:** CV with only name, experience, and skills

**Output:**
```json
{
  "first_name": "Alex",
  "last_name": "Brown",
  "email": null,
  "phone": null,
  "skills": ["Python", "JavaScript"]
}
```

**Result:** ✅ Success - Contact info optional

---

### Scenario 2: Resume with No Skills Section

**Input:** CV with name, email, phone, but no skills section

**Output:**
```json
{
  "first_name": "Taylor",
  "last_name": "Davis",
  "email": "taylor@example.com",
  "phone": "+1234567890",
  "skills": []
}
```

**Result:** ✅ Success - Skills optional

---

### Scenario 3: Resume with Invalid Phone Format

**Input:** Phone number "555-CALL-NOW" (invalid)

**Output:**
```json
{
  "first_name": "Chris",
  "last_name": "Wilson",
  "email": "chris@example.com",
  "phone": null,
  "skills": ["Python"]
}
```

**Result:** ✅ Success - Invalid phone rejected gracefully

---

### Scenario 4: Resume with No Name

**Input:** CV with no name information

**Output:**
```json
{
  "first_name": "Unknown",
  "last_name": "Unknown",
  "email": "unknown@example.com",
  "phone": null,
  "skills": ["Java"]
}
```

**Result:** ⚠️ Success but flag for review

---

## Best Practices

### For Users

1. **Review Missing Data**
   - If email/phone is null, verify manually
   - Consider contacting candidate

2. **Understand Defaults**
   - "Unknown" = Required field not found
   - `null` = Optional field not found
   - `[]` = No items in list

3. **Validate Output**
   - Check the generated JSON
   - Verify critical fields like email
   - Look for quality issues

### For Developers

1. **Always Handle Optionals**
   - Check for `null` before using email/phone
   - Use `.get()` with defaults

2. **Distinguish Required vs Optional**
   - Required: First name, last name
   - Optional: Email, phone, skills

3. **Provide Feedback**
   - Show what's missing in UI
   - Display ❌ for missing optional fields
   - Don't fail extraction

---

## Data Quality Metrics

### Good Quality CV
- ✅ Name: Present
- ✅ Email: Valid format
- ✅ Phone: Valid format
- ✅ Skills: 3+ items

### Acceptable Quality CV
- ✅ Name: Present
- ⚠️ Email: Missing or invalid
- ✅ Phone: Valid
- ✅ Skills: 1-2 items

### Poor Quality CV
- ✅ Name: Present (or Unknown)
- ❌ Email: Missing
- ❌ Phone: Missing
- ❌ Skills: Empty

---

## Troubleshooting

### "What if email looks valid but isn't?"
- Validation uses regex pattern
- System assumes valid format = valid email
- Consider additional verification

### "Why is phone null when I see a number?"
- Must have 10+ digits (minimum standard)
- Phone format: `+1-234-567-8900` or `+1234567890`
- Very short numbers are rejected

### "Why is name 'Unknown'?"
- Name was not found in CV
- Or name was too short (<2 chars)
- Requires manual review

### "Can I make email/phone required?"
- Edit `src/utils/data_models.py`
- Remove `Optional` from field definition
- System will fail if data missing

---

## Summary

| Field | Required? | Missing Value | Behavior |
|-------|-----------|---------------|----------|
| first_name | ✅ Yes | "Unknown" | Continues |
| last_name | ✅ Yes | "Unknown" | Continues |
| email | ❌ No | null | Continues |
| phone | ❌ No | null | Continues |
| skills | ❌ No | [] | Continues |

**Key Point:** System never fails due to missing optional data. It extracts what's available and returns sensible defaults for what's missing.

---

## Questions?

Refer to:
- `src/agent/extraction_agent.py` - Extraction logic
- `src/utils/data_models.py` - Data validation
- `src/ui/cli.py` - Output formatting
