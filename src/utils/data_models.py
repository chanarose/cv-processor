from pydantic import BaseModel, field_validator
from typing import List, Optional
import re

class Skill(BaseModel):
    name: str
    proficiency: Optional[str] = None

class CVData(BaseModel):
    first_name: str
    last_name: str
    email: Optional[str] = None      # Optional - may not be in CV
    phone: Optional[str] = None      # Optional - may not be in CV
    skills: List[Skill] = []         # Optional - defaults to empty list

    @field_validator('email', mode='before')
    @classmethod
    def validate_email(cls, v):
        if not v or v == "" or v == "null":
            return None  # Email is optional

        v = str(v).strip()
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v.lower()):
            # Invalid format - return None instead of raising error
            return None
        return v.lower()

    @field_validator('phone', mode='before')
    @classmethod
    def validate_phone(cls, v):
        if not v or v == "" or v == "null":
            return None  # Phone is optional

        v = str(v).strip()
        phone_clean = re.sub(r'[^\d+]', '', v)
        if len(phone_clean) < 10:
            # Invalid format - return None instead of raising error
            return None
        return phone_clean

    @field_validator('first_name', 'last_name', mode='before')
    @classmethod
    def validate_names(cls, v):
        if not v or v == "null":
            return "Unknown"  # Names always need something

        v = str(v).strip()
        if len(v) < 2:
            return "Unknown"  # Too short, use default

        return v.strip().title()

    @field_validator('skills', mode='before')
    @classmethod
    def validate_skills(cls, v):
        if not v or v == "null":
            return []  # Empty list if no skills

        if not isinstance(v, list):
            return []

        # Filter out invalid skills
        return [
            s for s in v
            if isinstance(s, dict) and s.get("name") and str(s.get("name")).strip()
        ]

class ExtractionResult(BaseModel):
    success: bool
    data: Optional[CVData] = None
    errors: List[str] = []
    raw_text: str = ""
