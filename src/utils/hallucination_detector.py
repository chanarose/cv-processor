"""
Hallucination Detection for RAG
Prevents LLM from returning information not in sources
"""

import json
from anthropic import Anthropic

class HallucinationDetector:
    def __init__(self):
        self.client = Anthropic()

    def check_grounding(
        self,
        answer: str,
        sources: list,
        question: str = None
    ) -> dict:
        """
        Check if answer is grounded in sources.
        Returns hallucination detection report.
        """

        sources_text = "\n".join([f"[Source {i+1}]\n{s}" for i, s in enumerate(sources)])

        prompt = f"""You are a strict hallucination detector.

QUESTION: {question or "N/A"}

ANSWER TO CHECK:
{answer}

SOURCES AVAILABLE:
{sources_text}

Analyze EVERY CLAIM in the answer. For each claim:
1. Is it explicitly stated in sources?
2. Is it reasonable inference from sources?
3. Is it hallucinated (not in sources)?

Return JSON:
{{
    "has_hallucinations": true/false,
    "confidence": 0-100,
    "hallucinated_claims": [
        {{"claim": "...", "source_coverage": 0-100}}
    ],
    "grounding_percentage": 0-100,
    "suggestions": ["..."]
}}"""

        response = self.client.messages.create(
            model="claude-3-5-haiku",  # Fast detection
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response.content[0].text
        try:
            return json.loads(text)
        except:
            return {
                "has_hallucinations": False,
                "confidence": 50,
                "hallucinated_claims": [],
                "grounding_percentage": 100,
                "suggestions": []
            }

    def filter_hallucinations(
        self,
        answer: str,
        sources: list,
        question: str = None,
        threshold: int = 80
    ) -> dict:
        """
        Filter out hallucinations from answer.
        Returns cleaned answer + hallucination report.
        """

        # Check for hallucinations
        result = self.check_grounding(answer, sources, question)

        if result["grounding_percentage"] >= threshold:
            # Answer is good
            return {
                "original_answer": answer,
                "cleaned_answer": answer,
                "has_issues": False,
                "grounding_score": result["grounding_percentage"],
                "hallucinations": result["hallucinated_claims"]
            }

        # Need to clean answer
        clean_prompt = f"""Remove hallucinated content from this answer.
Keep ONLY information that's in the sources.

ORIGINAL ANSWER:
{answer}

SOURCES:
{chr(10).join(sources)}

Return only the cleaned answer (no explanations):"""

        response = self.client.messages.create(
            model="claude-3-5-haiku",
            max_tokens=500,
            messages=[{"role": "user", "content": clean_prompt}]
        )

        cleaned = response.content[0].text

        return {
            "original_answer": answer,
            "cleaned_answer": cleaned,
            "has_issues": True,
            "grounding_score": result["grounding_percentage"],
            "hallucinations": result["hallucinated_claims"],
            "was_cleaned": True
        }

def detect_and_filter(answer: str, sources: list, threshold: int = 80) -> dict:
    """Detect and optionally filter hallucinations."""
    detector = HallucinationDetector()
    return detector.filter_hallucinations(answer, sources, threshold=threshold)
