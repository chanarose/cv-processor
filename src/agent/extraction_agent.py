import json
import re
from typing import Any
from anthropic import Anthropic
from dotenv import load_dotenv
from utils.data_models import CVData, ExtractionResult

load_dotenv()
client = Anthropic()

TOOLS = [
    {
        "name": "validate_email",
        "description": "Validate and normalize email address",
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {"type": "string", "description": "Email address to validate"}
            },
            "required": ["email"]
        }
    },
    {
        "name": "validate_phone",
        "description": "Validate and normalize phone number",
        "input_schema": {
            "type": "object",
            "properties": {
                "phone": {"type": "string", "description": "Phone number to validate"}
            },
            "required": ["phone"]
        }
    },
    {
        "name": "extract_skills",
        "description": "Extract and normalize technology skills from text",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text containing skills"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "validate_names",
        "description": "Validate and normalize first and last names",
        "input_schema": {
            "type": "object",
            "properties": {
                "first_name": {"type": "string"},
                "last_name": {"type": "string"}
            },
            "required": ["first_name", "last_name"]
        }
    }
]

def validate_email(email: str) -> dict:
    """Validate email format."""
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    email = email.strip().lower()
    if re.match(email_pattern, email):
        return {"valid": True, "email": email, "message": "Email is valid"}
    return {"valid": False, "email": email, "message": "Invalid email format"}

def validate_phone(phone: str) -> dict:
    """Validate and normalize phone number."""
    phone_clean = re.sub(r'[^\d+]', '', phone)
    if len(phone_clean) >= 10:
        return {"valid": True, "phone": phone_clean, "message": "Phone is valid"}
    return {"valid": False, "phone": phone, "message": "Phone must have at least 10 digits"}

def extract_skills(text: str) -> dict:
    """Extract skills from text (common tech skills)."""
    common_skills = [
        'Python', 'Java', 'JavaScript', 'C++', 'C#', 'Go', 'Rust', 'PHP', 'Ruby',
        'React', 'Vue', 'Angular', 'Django', 'Flask', 'FastAPI', 'Node.js',
        'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Git', 'SQL', 'MongoDB',
        'PostgreSQL', 'MySQL', 'Redis', 'Elasticsearch', 'Kafka', 'API Design',
        'REST', 'GraphQL', 'Microservices', 'CI/CD', 'Linux', 'Windows',
        'Machine Learning', 'TensorFlow', 'PyTorch', 'Data Analysis', 'Pandas'
    ]

    found_skills = []
    text_lower = text.lower()
    for skill in common_skills:
        if skill.lower() in text_lower:
            found_skills.append(skill)

    return {"skills": found_skills, "message": f"Found {len(found_skills)} skills"}

def validate_names(first_name: str, last_name: str) -> dict:
    """Validate names."""
    first_name = first_name.strip().title()
    last_name = last_name.strip().title()

    if len(first_name) >= 2 and len(last_name) >= 2:
        return {
            "valid": True,
            "first_name": first_name,
            "last_name": last_name,
            "message": "Names are valid"
        }
    return {
        "valid": False,
        "first_name": first_name,
        "last_name": last_name,
        "message": "Names must be at least 2 characters each"
    }

def process_tool_call(tool_name: str, tool_input: dict) -> str:
    """Process tool calls from the agent."""
    if tool_name == "validate_email":
        result = validate_email(tool_input["email"])
    elif tool_name == "validate_phone":
        result = validate_phone(tool_input["phone"])
    elif tool_name == "extract_skills":
        result = extract_skills(tool_input["text"])
    elif tool_name == "validate_names":
        result = validate_names(tool_input["first_name"], tool_input["last_name"])
    else:
        result = {"error": f"Unknown tool: {tool_name}"}

    return json.dumps(result)

def extract_json_from_response(text: str) -> str:
    """Extract JSON from response text, handling nested structures."""
    text = text.strip()

    # Find first { and track nesting to find matching }
    start_idx = text.find('{')
    if start_idx == -1:
        return None

    brace_count = 0
    for i in range(start_idx, len(text)):
        if text[i] == '{':
            brace_count += 1
        elif text[i] == '}':
            brace_count -= 1
            if brace_count == 0:
                return text[start_idx:i+1]

    return None


def extract_cv_data(cv_text: str) -> ExtractionResult:
    """Extract structured data from CV text using Claude Agent."""
    messages = [
        {
            "role": "user",
            "content": f"""Extract the following information from the CV. Search THOROUGHLY in ALL sections.

⚠️ IMPORTANT: Information may appear in DIFFERENT sections than expected!
- Email might be in: Contact Info, Personal Info, header, footer, conclusion
- Phone might be in: Contact Info, any section
- Skills might be scattered: Skills section, Job descriptions, Projects
- Names might be in: Header, Objective, Name section, any location

🔍 SEARCH RULES:
- Look for email patterns ANYWHERE: xxx@xxx.xxx format
- Look for phone patterns ANYWHERE: +1-234-567-8900, (555) 123-4567
- Extract names from: Header, Objective, any section with "Name:"
- Extract technologies from: ENTIRE document, all sections

1. First name and last name (use validate_names tool)
   - REQUIRED: Must extract at least first name
   - Search in: Header, name section, objective, any section
   - If not found: Use "Unknown" as fallback

2. Email address (use validate_email tool)
   - OPTIONAL: If not found in CV, use null
   - Search EVERYWHERE: ALL sections, header, footer
   - If multiple emails found: Use work/primary email
   - If invalid format: use null

3. Phone number (use validate_phone tool)
   - OPTIONAL: If not found in CV, use null
   - Search EVERYWHERE: ALL sections, header, footer
   - If multiple numbers: Use primary business number
   - If invalid format: use null

4. Core technologies/skills (use extract_skills tool)
   - OPTIONAL: If none found, use empty array []
   - Search ENTIRE document, not just skills section
   - Extract from: Job descriptions, project details, tools mentioned

CV Text:
{cv_text}

After using the tools, provide the final extracted data in this JSON format:
{{
    "first_name": "..." or "Unknown",
    "last_name": "..." or "Unknown",
    "email": "valid-email@example.com" or null,
    "phone": "+1234567890" or null,
    "skills": [
        {{"name": "Python", "proficiency": "Expert"}},
        ...
    ] or [],
    "extraction_confidence": 0.0-1.0,
    "missing_fields": ["email", "phone"] or []
}}

RULES:
- If ANY field is missing, do NOT fail - provide null or empty
- Always extract at least first_name or use "Unknown"
- Return valid JSON regardless of missing data
- Search thoroughly in ALL sections before returning null"""
        }
    ]

    errors = []

    while True:
        response = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=4096,
            tools=TOOLS,
            messages=messages
        )

        if response.stop_reason == "tool_use":
            tool_results = []
            for content_block in response.content:
                if content_block.type == "tool_use":
                    tool_name = content_block.name
                    tool_input = content_block.input
                    tool_use_id = content_block.id

                    tool_result = process_tool_call(tool_name, tool_input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": tool_result
                    })

            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

        else:
            text_response = ""
            for content_block in response.content:
                if hasattr(content_block, "text"):
                    text_response += content_block.text

            try:
                json_str = extract_json_from_response(text_response)
                if json_str:
                    cv_data_dict = json.loads(json_str)

                    # Handle missing fields with defaults
                    cv_data_dict = handle_missing_fields(cv_data_dict)

                    cv_data = CVData(**cv_data_dict)
                    return ExtractionResult(
                        success=True,
                        data=cv_data,
                        raw_text=cv_text
                    )
            except (json.JSONDecodeError, ValueError) as e:
                errors.append(f"Parsing error: {str(e)}")
            except TypeError as e:
                errors.append(f"Validation error: Missing required field - {str(e)}")

            break

    return ExtractionResult(
        success=False,
        errors=errors or ["Failed to extract CV data"],
        raw_text=cv_text
    )


def handle_missing_fields(cv_data_dict: dict) -> dict:
    """Handle missing or invalid fields with sensible defaults."""

    # First name (required, use "Unknown" if missing)
    if not cv_data_dict.get("first_name") or cv_data_dict.get("first_name") in ["null", None]:
        cv_data_dict["first_name"] = "Unknown"

    # Last name (optional, use "Unknown" if missing)
    if not cv_data_dict.get("last_name") or cv_data_dict.get("last_name") in ["null", None]:
        cv_data_dict["last_name"] = "Unknown"

    # Email (optional, use empty string if missing/invalid)
    email = str(cv_data_dict.get("email", "")).strip()
    if email == "null" or not email or not is_valid_email(email):
        cv_data_dict["email"] = ""

    # Phone (optional, use empty string if missing/invalid)
    phone = str(cv_data_dict.get("phone", "")).strip()
    if phone == "null" or not phone or not is_valid_phone(phone):
        cv_data_dict["phone"] = ""

    # Skills (optional, use empty list if missing)
    skills = cv_data_dict.get("skills", [])
    if not skills or skills == "null" or skills is None:
        cv_data_dict["skills"] = []
    elif isinstance(skills, list):
        cv_data_dict["skills"] = [
            {"name": str(s.get("name", "")).strip(), "proficiency": s.get("proficiency")}
            for s in skills
            if isinstance(s, dict) and s.get("name")
        ]
    else:
        cv_data_dict["skills"] = []

    return cv_data_dict


def is_valid_email(email: str) -> bool:
    """Check if email format is valid."""
    if not email:
        return False
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, email.lower()))


def is_valid_phone(phone: str) -> bool:
    """Check if phone format is valid."""
    if not phone:
        return False
    phone_clean = re.sub(r'[^\d+]', '', phone)
    return len(phone_clean) >= 10
