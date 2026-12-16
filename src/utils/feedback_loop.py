"""
Feedback Loop & Continuous Improvement
Learns from corrections and mistakes
"""

import json
from datetime import datetime
from pathlib import Path

class FeedbackLoop:
    """
    Tracks corrections and uses them to improve future answers.
    """

    def __init__(self, log_file: str = "correction_log.json"):
        self.log_file = Path(log_file)
        self.corrections = self._load_log()

    def _load_log(self) -> list:
        """Load correction history."""
        if self.log_file.exists():
            with open(self.log_file) as f:
                return json.load(f)
        return []

    def _save_log(self):
        """Save correction history."""
        with open(self.log_file, 'w') as f:
            json.dump(self.corrections, f, indent=2)

    def log_correction(
        self,
        question: str,
        original_answer: str,
        corrected_answer: str,
        issue_type: str,
        confidence_before: int,
        confidence_after: int
    ):
        """Log a correction for learning."""

        correction = {
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "original_answer": original_answer,
            "corrected_answer": corrected_answer,
            "issue_type": issue_type,  # "hallucination", "low_quality", "incomplete"
            "confidence_before": confidence_before,
            "confidence_after": confidence_after,
            "improved": confidence_after > confidence_before
        }

        self.corrections.append(correction)
        self._save_log()

        print(f"[Logged] {issue_type}: {confidence_before}% → {confidence_after}%")

    def get_improvement_patterns(self) -> dict:
        """Analyze patterns in corrections."""

        if not self.corrections:
            return {}

        # Group by issue type
        by_issue = {}
        for corr in self.corrections:
            issue = corr["issue_type"]
            if issue not in by_issue:
                by_issue[issue] = []
            by_issue[issue].append(corr)

        # Calculate stats
        stats = {}
        for issue, corrections in by_issue.items():
            improvements = [c for c in corrections if c["improved"]]
            stats[issue] = {
                "total": len(corrections),
                "successful": len(improvements),
                "success_rate": len(improvements) / len(corrections) * 100,
                "avg_improvement": sum(c["confidence_after"] - c["confidence_before"]
                                      for c in improvements) / len(improvements) if improvements else 0
            }

        return stats

    def suggest_prompt_improvements(self) -> list:
        """Suggest how to improve system prompts based on failures."""

        failures = [c for c in self.corrections if not c["improved"]]

        if not failures:
            return ["All corrections successful! System is learning well."]

        suggestions = []

        # Analyze failure patterns
        hallucination_failures = [f for f in failures if f["issue_type"] == "hallucination"]
        if hallucination_failures:
            suggestions.append(
                f"Hallucinations still happening ({len(hallucination_failures)} times) - "
                "Consider: stricter source grounding rules, more explicit 'only from sources' constraints"
            )

        low_quality_failures = [f for f in failures if f["issue_type"] == "low_quality"]
        if low_quality_failures:
            suggestions.append(
                f"Low quality answers persist ({len(low_quality_failures)} times) - "
                "Consider: better few-shot examples, more context window, better chunking"
            )

        return suggestions

class AdaptivePromptBuilder:
    """
    Build prompts that adapt based on correction history.
    """

    def __init__(self, feedback_loop: FeedbackLoop):
        self.feedback = feedback_loop

    def build_extraction_prompt(self, cv_text: str) -> str:
        """Build adaptive extraction prompt."""

        # Check if we've had hallucination issues
        patterns = self.feedback.get_improvement_patterns()
        hallucination_issues = patterns.get("hallucination", {}).get("total", 0)

        base_prompt = f"""Extract information from this CV:

{cv_text}

CRITICAL RULES:
1. Only extract information explicitly in the CV
2. Do NOT infer or add information
3. If field not found, use null/empty
4. Verify all extracted data exists in CV
"""

        # Adapt based on history
        if hallucination_issues > 2:
            base_prompt += """
ADDITIONAL CONSTRAINT (learned from corrections):
- For each field, cite the exact location in CV
- Do NOT infer dates, companies, or names
- Only use information that appears verbatim or near-verbatim"""

        return base_prompt

    def build_query_prompt(self, question: str, sources: list) -> str:
        """Build adaptive query prompt."""

        patterns = self.feedback.get_improvement_patterns()
        quality_issues = patterns.get("low_quality", {}).get("total", 0)

        base_prompt = f"""Answer this question ONLY using the provided sources:

QUESTION: {question}

SOURCES:
{chr(10).join(sources)}

RULES:
1. Answer only if information is in sources
2. Cite which source you use
3. If not found, say 'Not found in CV'
"""

        # Adapt based on history
        if quality_issues > 2:
            base_prompt += """
ADDITIONAL CONSTRAINT (learned from corrections):
- Provide specific examples and quotes
- Explain reasoning using source content
- Be thorough but concise"""

        return base_prompt
