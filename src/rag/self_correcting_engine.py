"""
Self-Correcting RAG Engine
Automatically detects and fixes hallucinations, validation errors, etc.
"""

from anthropic import Anthropic
from rag.query_engine import CVQueryEngine
from utils.hallucination_detector import HallucinationDetector
from utils.judge import get_judge
import json

class SelfCorrectingCVQueryEngine(CVQueryEngine):
    """
    Extended query engine with self-correction capabilities.
    Automatically fixes issues when detected.
    """

    def __init__(self, vector_store):
        super().__init__(vector_store)
        self.client = Anthropic()
        self.hallucination_detector = HallucinationDetector()
        self.judge = get_judge()
        self.max_corrections = 3  # Try up to 3 times
        self.correction_history = []

    def answer_question_with_correction(self, question: str, top_k: int = None) -> dict:
        """
        Answer question with automatic self-correction.
        If validation fails, automatically regenerates answer.
        """

        attempt = 0
        last_result = None

        while attempt < self.max_corrections:
            attempt += 1
            print(f"[Attempt {attempt}]")

            # Get answer
            result = self.answer_question(question, top_k)
            last_result = result

            # Check for hallucinations
            hallucinations = result.get("hallucination_check", {})
            has_hallucinations = hallucinations.get("has_hallucinations", False)
            grounding = hallucinations.get("grounding_percentage", 100)

            # Check quality
            quality = result.get("quality_score", 70)

            print(f"  Grounding: {grounding}% | Quality: {quality}")

            # If good - return
            if grounding >= 85 and quality >= 75:
                result["self_corrected"] = False
                result["attempts"] = attempt
                return result

            # If bad - try to fix
            print(f"  Issues found - attempting correction...")
            corrected = self._attempt_correction(
                question=question,
                current_answer=result["answer"],
                sources=result["sources"],
                issues=hallucinations,
                quality_score=quality
            )

            if corrected:
                # Update result with corrected answer
                result["answer"] = corrected["corrected_answer"]
                result["self_corrected"] = True
                result["correction_reason"] = corrected["reason"]
                result["attempts"] = attempt
                return result

        # If all corrections failed
        last_result["self_corrected"] = False
        last_result["attempts"] = attempt
        last_result["warning"] = "Could not achieve high confidence despite corrections"
        return last_result

    def _attempt_correction(
        self,
        question: str,
        current_answer: str,
        sources: list,
        issues: dict,
        quality_score: int
    ) -> dict:
        """
        Attempt to correct the answer.
        """

        reason = ""
        if issues.get("has_hallucinations"):
            reason = "Hallucinations detected - removing unsourced claims"
        elif quality_score < 75:
            reason = "Low quality - regenerating with stricter grounding"
        else:
            reason = "Generic improvement attempt"

        # Build correction prompt
        sources_text = "\n".join([f"[Source {i+1}]\n{s}" for i, s in enumerate(sources)])

        prompt = f"""You are correcting a CV answer that has issues.

QUESTION: {question}

CURRENT ANSWER (PROBLEMATIC):
{current_answer}

AVAILABLE SOURCES (use ONLY these):
{sources_text}

ISSUES TO FIX:
- Hallucinations: {issues.get('has_hallucinations', False)}
- Grounding: {issues.get('grounding_percentage', 100)}%
- Quality: {quality_score}%

RULES FOR CORRECTION:
1. Answer ONLY from sources
2. Remove ANY unsourced claims
3. Be concise and direct
4. If not in sources, say "Not found in CV"
5. Always cite which source you use

Provide ONLY the corrected answer (no explanations):"""

        try:
            response = self.client.messages.create(
                model="claude-opus-5-5",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )

            corrected_answer = response.content[0].text

            # Verify correction improved things
            new_hallucination_check = self.hallucination_detector.check_grounding(
                corrected_answer, sources, question
            )

            new_grounding = new_hallucination_check.get("grounding_percentage", 100)

            if new_grounding >= 85:
                return {
                    "corrected_answer": corrected_answer,
                    "reason": reason,
                    "new_grounding": new_grounding
                }
            else:
                return None  # Correction didn't help

        except Exception as e:
            print(f"  Correction failed: {e}")
            return None

    def validate_and_fix_extraction(self, extracted_data: dict, cv_text: str) -> dict:
        """
        Validate extraction and auto-fix if issues found.
        """

        # Check extraction quality
        validation = self.judge.validate_extraction(extracted_data, cv_text)

        if validation.get("is_valid", False):
            return {
                "data": extracted_data,
                "is_valid": True,
                "confidence": validation.get("confidence", 100),
                "was_corrected": False
            }

        # Extraction has issues - try to fix
        print("Extraction issues found - auto-correcting...")

        fix_prompt = f"""Fix this incomplete CV extraction:

CURRENT EXTRACTION:
{json.dumps(extracted_data, indent=2)}

ISSUES:
{chr(10).join(validation.get('issues', []))}

SUGGESTIONS:
{chr(10).join(validation.get('suggestions', []))}

ORIGINAL CV:
{cv_text[:1000]}...

Return ONLY valid JSON with ALL required fields filled:
{{
    "first_name": "...",
    "last_name": "...",
    "email": "...",
    "phone": "...",
    "skills": [...]
}}"""

        try:
            response = self.client.messages.create(
                model="claude-opus-5-5",
                max_tokens=500,
                messages=[{"role": "user", "content": fix_prompt}]
            )

            text = response.content[0].text
            corrected = json.loads(text)

            return {
                "data": corrected,
                "is_valid": True,
                "confidence": 85,
                "was_corrected": True,
                "original_issues": validation.get("issues", [])
            }
        except Exception as e:
            print(f"Correction failed: {e}")
            return {
                "data": extracted_data,
                "is_valid": False,
                "confidence": validation.get("confidence", 50),
                "was_corrected": False,
                "error": str(e)
            }
