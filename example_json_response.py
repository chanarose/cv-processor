#!/usr/bin/env python3
"""
Example: RAG returning structured JSON responses
Shows how to get answers in JSON format from the RAG system
"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.query_logic import QueryLogic
import json

# Sample CV
SAMPLE_CV = """
John Doe
john@example.com | (555) 123-4567

PROFESSIONAL SUMMARY
Software engineer with 5 years of experience in Python and JavaScript.

PROFESSIONAL EXPERIENCE
Senior Developer | TechCorp | 2020 - Present
- Led team of 3 developers
- Built microservices with Python and FastAPI
- Improved performance by 40%

Junior Developer | StartupXYZ | 2018 - 2020
- Developed full-stack web applications
- Used React and Node.js

EDUCATION
Bachelor of Computer Science | State University | 2018

SKILLS
Python, JavaScript, React, Node.js, Docker, Kubernetes, AWS, PostgreSQL
"""


def ask_json(cv_text: str, questions: list) -> dict:
    """
    Get RAG answers as JSON structure.

    Returns:
        {
            "cv_loaded": true,
            "total_chunks": int,
            "answers": [
                {
                    "question": str,
                    "answer": str,
                    "sources_count": int
                }
            ]
        }
    """
    # Index CV
    vector_store = VectorStore()
    vector_store.add_cv(cv_text)

    query_logic = QueryLogic(vector_store)

    results = {
        "cv_loaded": True,
        "total_chunks": len(vector_store.chunks),
        "answers": []
    }

    # Answer each question
    for question in questions:
        answer_result = query_logic.answer(question)

        results["answers"].append({
            "question": question,
            "answer": answer_result["answer"],
            "sources_count": len(answer_result["sources"])
        })

    return results


if __name__ == "__main__":

    questions = [
        "How many years of experience does John have?",
        "What programming languages does John know?",
        "Did John work at TechCorp?",
        "What was John's most recent job title?",
    ]

    print("=" * 60)
    print("RAG SYSTEM - JSON OUTPUT EXAMPLE")
    print("=" * 60)

    # Get JSON response
    json_response = ask_json(SAMPLE_CV, questions)

    # Print formatted JSON
    print("\n📄 JSON Response from RAG:\n")
    print(json.dumps(json_response, indent=2, ensure_ascii=False))

    # Pretty print each answer
    print("\n" + "=" * 60)
    print("FORMATTED ANSWERS")
    print("=" * 60)

    for i, item in enumerate(json_response["answers"], 1):
        print(f"\n[Q{i}] {item['question']}")
        print(f"[A{i}] {item['answer']}")
        print(f"      └─ {item['sources_count']} source(s)")
