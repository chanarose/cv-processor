#!/usr/bin/env python3
"""Debug section extraction"""

import sys
import re
sys.path.insert(0, 'src')

SHAI_CV = """
Shai Fertig
0523307590 | 732-934-1401 | shaulfertig@gmail.com | LinkedIn

PROFESSIONAL SUMMARY
Results-driven Healthcare Recruiter and Business Development Professional.

CORE COMPETENCIES
Full-Cycle Recruitment, AI-Powered CRM Systems & Automation

PROFESSIONAL EXPERIENCE
Director of Healthcare Recruiting | RAM Healthcare Recruiting | 2022 - Present

EDUCATION
MBA - Bar-Ilan University

SKILLS
Microsoft Office Suite, Communication, Cold Calling
"""

common_headers = [
    'PROFESSIONAL EXPERIENCE', 'PROFESSIONAL SUMMARY', 'PROFESSIONAL BACKGROUND',
    'WORK EXPERIENCE', 'EMPLOYMENT', 'EXPERIENCE',
    'CORE COMPETENCIES',
    'EDUCATION', 'ACADEMIC', 'ACADEMICS',
    'SKILLS', 'TECHNICAL SKILLS', 'COMPETENCIES',
    'CERTIFICATION', 'CERTIFICATIONS', 'LICENSES',
    'PROJECTS', 'PORTFOLIO', 'PUBLICATIONS',
    'LANGUAGES', 'LANGUAGE',
    'SUMMARY', 'PROFILE', 'OBJECTIVE', 'ABOUT',
    'AWARDS', 'HONORS',
    'PERSONAL',
]

header_pattern = '|'.join(common_headers)
pattern = rf'(?:^|\n)(?:{header_pattern})[:\s]*\n(.*?)(?=\n(?:{header_pattern})[:\s]*\n|\Z)'

print("Pattern:")
print(pattern[:100])
print()

print("Text:")
print(SHAI_CV)
print()

matches = list(re.finditer(pattern, SHAI_CV, re.IGNORECASE | re.DOTALL))

print(f"Found {len(matches)} sections:")
for i, match in enumerate(matches):
    full_match = match.group(0)
    section_header = full_match.split('\n')[0].strip().rstrip(':').title()
    section_content = match.group(1)[:100]
    print(f"{i}. {section_header}: {section_content.replace(chr(10), ' ')}...")
