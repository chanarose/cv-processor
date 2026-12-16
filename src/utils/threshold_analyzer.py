"""
Threshold Analysis & Decision System
How to decide if a similarity score is "good enough"
"""

import numpy as np
from typing import List, Tuple, Dict

class ThresholdAnalyzer:
    """Analyze and determine optimal similarity thresholds."""

    def __init__(self):
        # Empirically determined thresholds
        self.thresholds = {
            "exact_match": 0.90,      # 90%+ = definitely use it
            "highly_relevant": 0.75,  # 75-90% = very good
            "relevant": 0.60,         # 60-75% = probably relevant
            "marginal": 0.45,         # 45-60% = borderline
            "noise": 0.30,            # <45% = likely noise/irrelevant
        }

    def classify_score(self, score: float) -> str:
        """Classify a similarity score."""
        if score >= self.thresholds["exact_match"]:
            return "EXACT_MATCH"
        elif score >= self.thresholds["highly_relevant"]:
            return "HIGHLY_RELEVANT"
        elif score >= self.thresholds["relevant"]:
            return "RELEVANT"
        elif score >= self.thresholds["marginal"]:
            return "MARGINAL"
        else:
            return "NOISE"

    def analyze_scores(self, scores: List[float]) -> Dict:
        """Analyze a list of scores."""
        scores = np.array(scores)

        classifications = {
            "EXACT_MATCH": sum(s >= self.thresholds["exact_match"] for s in scores),
            "HIGHLY_RELEVANT": sum(
                self.thresholds["highly_relevant"] <= s < self.thresholds["exact_match"]
                for s in scores
            ),
            "RELEVANT": sum(
                self.thresholds["relevant"] <= s < self.thresholds["highly_relevant"]
                for s in scores
            ),
            "MARGINAL": sum(
                self.thresholds["marginal"] <= s < self.thresholds["relevant"]
                for s in scores
            ),
            "NOISE": sum(s < self.thresholds["marginal"] for s in scores),
        }

        return {
            "total_scores": len(scores),
            "classifications": classifications,
            "statistics": {
                "min": float(scores.min()),
                "max": float(scores.max()),
                "mean": float(scores.mean()),
                "median": float(np.median(scores)),
                "std": float(scores.std()),
            },
            "distribution": {
                "above_90": sum(s >= 0.90 for s in scores),
                "above_75": sum(s >= 0.75 for s in scores),
                "above_60": sum(s >= 0.60 for s in scores),
                "above_45": sum(s >= 0.45 for s in scores),
            }
        }

class DynamicThresholdCalculator:
    """Calculate optimal threshold based on query characteristics."""

    @staticmethod
    def calculate_threshold(
        scores: List[float],
        query_specificity: str = "medium"  # low, medium, high
    ) -> float:
        """
        Calculate optimal threshold dynamically.

        Args:
            scores: List of similarity scores from retrieval
            query_specificity: How specific is the query?
                - "high": Very specific question (narrow topic)
                - "medium": Normal question
                - "low": Broad question

        Returns:
            Recommended threshold
        """

        scores = np.array(scores)
        mean_score = scores.mean()
        std_score = scores.std()

        # Strategy: Use mean - 0.5*std as dynamic threshold
        # This adapts to the query's score distribution

        base_threshold = max(mean_score - 0.5 * std_score, 0.3)

        # Adjust based on query specificity
        specificity_adjustments = {
            "high": 0.1,      # Higher threshold for specific queries
            "medium": 0.0,    # Normal threshold
            "low": -0.1,      # Lower threshold for broad queries
        }

        threshold = base_threshold + specificity_adjustments.get(query_specificity, 0)

        return max(0.3, min(threshold, 0.9))  # Clamp between 0.3 and 0.9

    @staticmethod
    def adaptive_threshold(
        scores: List[Tuple[str, float]],
        target_count: int = 5
    ) -> float:
        """
        Find threshold that returns roughly target_count results.

        Args:
            scores: List of (chunk, score) tuples
            target_count: How many results do we want?

        Returns:
            Threshold that achieves ~target_count results
        """

        sorted_scores = sorted([s for _, s in scores], reverse=True)

        if len(sorted_scores) <= target_count:
            return sorted_scores[-1] if sorted_scores else 0.3

        # Return the score at target position
        return sorted_scores[target_count - 1]

class ThresholdDecisionEngine:
    """
    Decide whether to include a chunk or not.
    Multi-factor decision system.
    """

    def __init__(self):
        self.analyzer = ThresholdAnalyzer()

    def should_include_chunk(
        self,
        score: float,
        factors: Dict = None
    ) -> Dict:
        """
        Multi-factor decision on whether to include a chunk.

        Returns:
            {
                "include": bool,
                "confidence": 0-1,
                "reason": str,
                "factors": {
                    "similarity": score,
                    "is_above_base_threshold": bool,
                    "classification": str,
                    ...other factors
                }
            }
        """

        if factors is None:
            factors = {}

        classification = self.analyzer.classify_score(score)

        # Base decision: classification
        include_by_score = classification not in ["NOISE", "MARGINAL"]

        # Factor 1: Similarity score
        confidence = min(score, 1.0)  # Confidence = score itself

        # Factor 2: Position (early chunks more reliable)
        position_factor = factors.get("position", 1)  # 1 = first, 0.8 = fifth
        confidence *= position_factor

        # Factor 3: Section match (if question mentions section)
        section_match = factors.get("section_match", 1.0)
        if section_match > 0.5:
            confidence *= 1.1  # Boost if section matches

        # Factor 4: Length check (very short chunks often low quality)
        chunk_length = factors.get("chunk_length", 100)
        if chunk_length < 50:
            confidence *= 0.7  # Penalize very short chunks

        # Final decision
        decision_confidence = min(confidence, 1.0)

        # Include if:
        # - Score is not NOISE/MARGINAL
        # - Or confidence is high enough to override
        include = include_by_score or decision_confidence > 0.65

        reason_map = {
            "EXACT_MATCH": "High confidence match (90%+)",
            "HIGHLY_RELEVANT": "Very relevant content (75-90%)",
            "RELEVANT": "Relevant content (60-75%)",
            "MARGINAL": "Borderline - may include with low confidence",
            "NOISE": "Too low relevance - exclude",
        }

        return {
            "include": include,
            "confidence": float(decision_confidence),
            "classification": classification,
            "reason": reason_map.get(classification),
            "factors": {
                "similarity_score": float(score),
                "classification": classification,
                "position": position_factor,
                "section_match": section_match,
                "chunk_length": chunk_length,
                "final_confidence": float(decision_confidence)
            }
        }

def print_threshold_guide():
    """Print guide for understanding thresholds."""
    print("""
╔════════════════════════════════════════════════════════════════╗
║           SIMILARITY SCORE THRESHOLD GUIDE                      ║
╚════════════════════════════════════════════════════════════════╝

SCORE RANGES:

0.90+ [████████████████] EXACT MATCH
      • Use immediately
      • High confidence
      • Likely directly answers question

0.75-0.90 [████████████] HIGHLY RELEVANT
      • Definitely include
      • Clear semantic match
      • Strongly related content

0.60-0.75 [█████████] RELEVANT
      • Include with medium confidence
      • Useful supporting information
      • Related but not direct match

0.45-0.60 [██████] MARGINAL
      • Include only if needed more results
      • Weak semantic match
      • Background information

<0.45 [███] NOISE
      • Exclude
      • Likely irrelevant
      • Random coincidence

═══════════════════════════════════════════════════════════════════

DECISION FACTORS:

1. SIMILARITY SCORE
   - Primary factor
   - Cosine similarity: 0.0 (completely different) to 1.0 (identical)

2. POSITION/RANK
   - First result (rank 1) more reliable than 5th result
   - Even at same score, earlier = more confident

3. SECTION MATCH
   - If question asks about "[Experience]" and chunk is from [Experience]
   - Boost confidence by ~10%

4. CHUNK LENGTH
   - Very short chunks (<50 chars) are often noise
   - Longer chunks (>500 chars) have more context

5. MULTI-FACTOR COMBINATION
   - Score 0.65 alone: might skip
   - Score 0.65 + position 1 + section match = include

═══════════════════════════════════════════════════════════════════

RECOMMENDATION STRATEGY:

For RAG with Reranking:
├─ Retrieve: Top-10 (even with score 0.4+)
├─ Rerank: Filter to top-5 (score 0.6+)
└─ Generate: Use top-5 for context

For Quality-First RAG:
├─ Retrieve: Only score 0.65+
├─ Filter: Remove score <0.5
└─ Generate: Use filtered results

For Broad Queries:
├─ Lower threshold (0.50)
├─ More results = more context
└─ But also more noise

For Specific Queries:
├─ Higher threshold (0.70)
├─ Fewer but more relevant results
└─ Less noise/hallucination risk
    """)
