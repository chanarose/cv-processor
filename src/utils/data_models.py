from pydantic import BaseModel, EmailStr, field_validator
from typing import List, Optional
import re

class Skill(BaseModel):
    name: str
    proficiency: Optional[str] = None

class CVData(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: str
    skills: List[Skill]

    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        phone_clean = re.sub(r'[^\d+]', '', v)
        if len(phone_clean) < 10:
            raise ValueError('Phone number must have at least 10 digits')
        return v

    @field_validator('first_name', 'last_name')
    @classmethod
    def validate_names(cls, v):
        if not v or len(v) < 2:
            raise ValueError('Name must be at least 2 characters')
        return v.strip().title()

class ExtractionResult(BaseModel):
    success: bool
    data: Optional[CVData] = None
    errors: List[str] = []
    raw_text: str = ""
