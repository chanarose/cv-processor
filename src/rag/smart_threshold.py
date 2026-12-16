"""
Smart Threshold Implementation - Best Practices
Multi-factor decision system with confidence calibration
"""

class SmartThreshold:
    """Production-ready threshold system."""

    # Base thresholds
    MIN_SCORE = 0.45          # Absolute minimum
    BASE_THRESHOLD = 0.60     # Base decision threshold
    HIGH_CONFIDENCE = 0.75    # Include without question

    @staticmethod
    def decide(
        score: float,
        rank: int,
        section_match: bool = False,
        chunk_length: int = 200,
        query_specificity: str = "medium"
    ) -> dict:
        """
        Make decision with multi-factor confidence.

        Args:
            score: Cosine similarity (0-1)
            rank: Position in results (1 = first)
            section_match: Does chunk section match query?
            chunk_length: Length of chunk in characters
            query_specificity: "high", "medium", or "low"

        Returns:
            {
                "include": bool,
                "confidence": 0-1,
                "include_reason": str
            }
        """

        # Factor 1: Similarity score (baseline)
        confidence = score

        # Factor 2: Position boost
        # First result more reliable than 5th
        position_factor = 1.0 - (rank * 0.08)
        confidence *= position_factor

        # Factor 3: Section match
        # If chunk section matches question topic
        if section_match:
            confidence *= 1.2  # 20% boost

        # Factor 4: Chunk quality
        # Very short chunks are usually low quality
        if chunk_length < 50:
            confidence *= 0.7
        elif chunk_length < 100:
            confidence *= 0.85
        # Else: normal quality

        # Factor 5: Query specificity
        # Specific questions need higher threshold
        specificity_adjustment = {
            "high": 1.1,      # Higher bar for specific Q
            "medium": 1.0,    # Normal
            "low": 0.9        # Lower bar for broad Q
        }
        confidence *= specificity_adjustment.get(query_specificity, 1.0)

        # Normalize to 0-1
        confidence = min(confidence, 1.0)

        # Decision logic:
        # 1. Score must be above minimum
        # 2. Confidence must be reasonable
        # 3. High confidence overrides threshold

        include = False
        reason = ""

        if score < 0.45:
            # Too low - exclude
            include = False
            reason = "Score too low (< 0.45)"

        elif confidence > 0.75:
            # High confidence - definitely include
            include = True
            reason = "High confidence (> 75%)"

        elif confidence > 0.60:
            # Medium confidence - include
            include = True
            reason = "Medium confidence (60-75%)"

        elif confidence > 0.50:
            # Borderline - include only if position is good
            include = rank <= 3  # Include top-3 even at borderline
            reason = f"Borderline - {'included (top-3)' if include else 'excluded'}"

        else:
            # Low confidence - exclude
            include = False
            reason = "Low confidence (< 50%)"

        return {
            "include": include,
            "confidence": confidence,
            "score": score,
            "rank": rank,
            "include_reason": reason,
            "factors": {
                "similarity": score,
                "position": position_factor,
                "section_match": section_match,
                "chunk_length": chunk_length,
                "specificity": query_specificity,
                "final_confidence": confidence
            }
        }

    @staticmethod
    def filter_chunks(
        scored_chunks: list,  # [(chunk_text, score, metadata)]
        query_specificity: str = "medium"
    ) -> list:
        """
        Filter chunks based on smart threshold.

        Args:
            scored_chunks: List of (text, score, metadata)
            query_specificity: Query type

        Returns:
            List of filtered chunks with confidence scores
        """

        filtered = []

        for rank, (text, score, metadata) in enumerate(scored_chunks, 1):
            decision = SmartThreshold.decide(
                score=score,
                rank=rank,
                section_match=metadata.get("section_match", False),
                chunk_length=len(text),
                query_specificity=query_specificity
            )

            if decision["include"]:
                filtered.append({
                    "text": text,
                    "score": score,
                    "confidence": decision["confidence"],
                    "rank": rank,
                    "metadata": metadata
                })

        return filtered

# Example usage
if __name__ == "__main__":

    test_chunks = [
        ("Taliaz Health is current job", 0.92, {"section": "Experience"}),
        ("Weizmann Institute experience", 0.78, {"section": "Experience"}),
        ("Skills include AI and ML", 0.65, {"section": "Skills"}),
        ("Education at Bar-Ilan", 0.52, {"section": "Education"}),
        ("Some unrelated content", 0.35, {"section": "Other"}),
    ]

    print("SMART THRESHOLD DECISIONS\n")
    print("="*80)

    for text, score, metadata in test_chunks:
        decision = SmartThreshold.decide(
            score=score,
            rank=test_chunks.index((text, score, metadata)) + 1,
            section_match=metadata.get("section") == "Experience",
            chunk_length=len(text),
            query_specificity="high"
        )

        status = "✓ INCLUDE" if decision["include"] else "✗ EXCLUDE"
        print(f"{status} | Score: {score:.2f} | Confidence: {decision['confidence']:.1%}")
        print(f"       Text: {text[:50]}...")
        print(f"       Reason: {decision['include_reason']}\n")
