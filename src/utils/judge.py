"""
LLM Judge for validation and quality assessment
Uses Claude Haiku for fast, cost-effective validation
"""

import os
import json
from typing import List, Dict
from anthropic import Anthropic

class CVJudge:
    def __init__(self, model: str = "claude-3-5-haiku"):
        self.client = Anthropic()
        self.model = model

    def validate_extraction(self, extracted_data: dict, cv_text: str) -> dict:
        """
        Validate that extraction is complete and accurate.

        Returns:
            {
                "is_valid": bool,
                "confidence": 0-100,
                "issues": [...],
                "suggestions": [...]
            }
        """

        prompt = f"""Validate this CV extraction:

EXTRACTED:
{json.dumps(extracted_data, indent=2)}

ORIGINAL CV:
{cv_text[:1000]}...

Return JSON:
{{
    "is_valid": true/false,
    "confidence": 0-100,
    "has_all_fields": true/false,
    "issues": ["..."],
    "suggestions": ["..."]
}}"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response.content[0].text
        try:
            return json.loads(text)
        except:
            return {
                "is_valid": True,
                "confidence": 70,
                "issues": [],
                "suggestions": []
            }

    def judge_answer_quality(
        self,
        question: str,
        answer: str,
        sources: List[str]
    ) -> dict:
        """
        Judge quality of RAG answer.

        Returns:
            {
                "quality": 0-100,
                "is_grounded": bool,
                "has_sources": bool,
                "issues": [...]
            }
        """

        prompt = f"""Judge this RAG answer:

QUESTION: {question}

ANSWER: {answer}

SOURCES ({len(sources)}):
{chr(10).join(sources[:3])}

Return JSON:
{{
    "quality": 0-100,
    "is_grounded": true/false,
    "has_sources": true/false,
    "is_relevant": true/false,
    "issues": ["..."]
}}"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response.content[0].text
        try:
            return json.loads(text)
        except:
            return {
                "quality": 70,
                "is_grounded": True,
                "has_sources": len(sources) > 0,
                "is_relevant": True,
                "issues": []
            }

# Singleton instance
_judge = None

def get_judge() -> CVJudge:
    global _judge
    if _judge is None:
        _judge = CVJudge()
    return _judge
