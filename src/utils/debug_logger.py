"""
Comprehensive Debug Logger
Shows every step of the RAG pipeline
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

class DebugLogger:
    """Log every step with detailed information."""

    def __init__(self, log_file: str = "debug_log.json"):
        self.log_file = Path(log_file)
        self.logs = []
        self.load_logs()

    def load_logs(self):
        """Load existing logs."""
        if self.log_file.exists():
            with open(self.log_file) as f:
                self.logs = json.load(f)

    def save_logs(self):
        """Save logs to file."""
        with open(self.log_file, 'w') as f:
            json.dump(self.logs, f, indent=2, default=str)

    def log_step(self, step: str, data: Dict[str, Any], level: str = "INFO"):
        """Log a processing step."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "step": step,
            "level": level,
            "data": data
        }
        self.logs.append(entry)
        self.save_logs()

        # Also print to console
        self._print_step(step, data, level)

    def _print_step(self, step: str, data: Dict, level: str):
        """Pretty print a step."""
        print(f"\n{'='*80}")
        print(f"[{level}] {step}")
        print(f"{'='*80}")

        for key, value in data.items():
            if isinstance(value, (dict, list)):
                print(f"{key}:")
                print(json.dumps(value, indent=2, default=str)[:500] + "...")
            else:
                print(f"{key}: {value}")

class PipelineTracer:
    """Trace through the entire RAG pipeline."""

    def __init__(self, debug: bool = True):
        self.debug = debug
        self.logger = DebugLogger() if debug else None
        self.pipeline_steps = []

    def trace_extraction(self, cv_text: str, extracted_data: Dict):
        """Trace extraction step."""
        if not self.debug:
            return

        self.logger.log_step("EXTRACTION", {
            "input_length": len(cv_text),
            "input_preview": cv_text[:200] + "...",
            "extracted_fields": {
                "first_name": extracted_data.get("first_name"),
                "last_name": extracted_data.get("last_name"),
                "email": extracted_data.get("email"),
                "phone": extracted_data.get("phone"),
                "skills_count": len(extracted_data.get("skills", []))
            },
            "skills_sample": extracted_data.get("skills", [])[:5]
        })

    def trace_chunking(self, chunks: List[str], metadata: List[Dict]):
        """Trace chunking step."""
        if not self.debug:
            return

        # Group chunks by section
        sections = {}
        for chunk, meta in zip(chunks, metadata):
            section = meta.get("section", "Unknown")
            if section not in sections:
                sections[section] = []
            sections[section].append(len(chunk))

        self.logger.log_step("CHUNKING", {
            "total_chunks": len(chunks),
            "sections": {sec: len(chs) for sec, chs in sections.items()},
            "chunk_sizes": {
                "min": min(len(c) for c in chunks),
                "max": max(len(c) for c in chunks),
                "avg": sum(len(c) for c in chunks) / len(chunks)
            },
            "sample_chunks": [
                {"section": m.get("section"), "text": c[:100] + "..."}
                for c, m in zip(chunks[:3], metadata[:3])
            ]
        })

    def trace_embedding(self, chunks: List[str], embeddings):
        """Trace embedding step."""
        if not self.debug:
            return

        self.logger.log_step("EMBEDDING", {
            "chunks_embedded": len(chunks),
            "embedding_dimensions": embeddings.shape[1],
            "embedding_shape": str(embeddings.shape),
            "embedding_stats": {
                "min": float(embeddings.min()),
                "max": float(embeddings.max()),
                "mean": float(embeddings.mean()),
                "std": float(embeddings.std())
            },
            "sample_embedding": embeddings[0][:10].tolist() + ["..."]
        })

    def trace_retrieval(self, question: str, top_k_results: List[tuple]):
        """Trace retrieval step."""
        if not self.debug:
            return

        results_data = []
        for i, (chunk, score) in enumerate(top_k_results, 1):
            results_data.append({
                "rank": i,
                "score": float(score),
                "confidence_percent": float(score * 100),
                "text_preview": chunk[:150] + "...",
                "text_length": len(chunk)
            })

        self.logger.log_step("RETRIEVAL", {
            "question": question,
            "top_k": len(top_k_results),
            "results": results_data,
            "score_range": {
                "highest": float(top_k_results[0][1]) if top_k_results else 0,
                "lowest": float(top_k_results[-1][1]) if top_k_results else 0
            }
        })

    def trace_reranking(self, top_10: List[tuple], reranked_top_5: List[tuple]):
        """Trace reranking step."""
        if not self.debug:
            return

        self.logger.log_step("RERANKING", {
            "input": len(top_10),
            "output": len(reranked_top_5),
            "before_reranking": [
                {"rank": i+1, "score": float(s)}
                for i, (_, s) in enumerate(top_10[:5])
            ],
            "after_reranking": [
                {"rank": i+1, "score": float(s)}
                for i, (_, s) in enumerate(reranked_top_5[:5])
            ],
            "score_improvement": {
                "before_avg": sum(s for _, s in top_10[:5]) / 5,
                "after_avg": sum(s for _, s in reranked_top_5[:5]) / 5
            }
        })

    def trace_generation(self, question: str, context: str, answer: str):
        """Trace generation step."""
        if not self.debug:
            return

        self.logger.log_step("GENERATION", {
            "question": question,
            "context_length": len(context),
            "context_preview": context[:200] + "...",
            "answer": answer,
            "answer_length": len(answer),
            "word_count": len(answer.split())
        })

    def trace_hybrid_search(self, query: str, bm25_results: List[tuple], vector_results: List[tuple], combined_results: List[tuple]):
        """Trace hybrid search results."""
        if not self.debug:
            return

        self.logger.log_step("HYBRID_SEARCH", {
            "query": query,
            "bm25_count": len(bm25_results),
            "vector_count": len(vector_results),
            "combined_count": len(combined_results),
            "bm25_top_5": [
                {"rank": i+1, "score": float(s)}
                for i, (_, s) in enumerate(bm25_results[:5])
            ],
            "vector_top_5": [
                {"rank": i+1, "score": float(s)}
                for i, (_, s) in enumerate(vector_results[:5])
            ],
            "combined_top_5": [
                {"rank": i+1, "score": float(s), "sources": meta.get("sources")}
                for i, (_, s, meta) in enumerate(combined_results[:5])
            ]
        })

    def trace_threshold_decisions(self, all_chunks: List[tuple], decisions: List[Dict]):
        """Trace Smart Threshold decisions for each chunk."""
        if not self.debug:
            return

        decisions_data = []
        for i, decision in enumerate(decisions):
            decisions_data.append({
                "rank": decision["rank"],
                "score": float(decision["score"]),
                "include": decision["decision"]["include"],
                "confidence": float(decision["decision"]["confidence"]),
                "reason": decision["decision"]["include_reason"],
                "factors": decision["decision"]["factors"]
            })

        self.logger.log_step("THRESHOLD_DECISIONS", {
            "total_chunks": len(all_chunks),
            "included": sum(1 for d in decisions_data if d["include"]),
            "excluded": sum(1 for d in decisions_data if not d["include"]),
            "decisions": decisions_data,
            "threshold_ranges": {
                "exact_match": "0.90+",
                "highly_relevant": "0.75-0.90",
                "relevant": "0.60-0.75",
                "marginal": "0.45-0.60",
                "noise": "<0.45"
            }
        })

    def trace_validation(self, answer: str, validation_result: Dict):
        """Trace validation step."""
        if not self.debug:
            return

        self.logger.log_step("VALIDATION", {
            "answer": answer[:200] + "...",
            "grounding_percentage": validation_result.get("grounding_percentage"),
            "quality_score": validation_result.get("quality_score"),
            "has_hallucinations": validation_result.get("has_hallucinations", False),
            "hallucinated_claims": validation_result.get("hallucinated_claims", []),
            "validation_confidence": validation_result.get("confidence")
        })

    def print_summary(self):
        """Print summary of all steps."""
        if not self.debug:
            return

        print("\n" + "="*80)
        print("PIPELINE SUMMARY")
        print("="*80)

        for log in self.logger.logs:
            print(f"✓ {log['step']} - {log['timestamp']}")

def enable_debug():
    """Enable debug mode globally."""
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    return PipelineTracer(debug=True)
