#!/usr/bin/env python3
"""
Simple Q&A - Direct interface for CV questions
"""

import sys
sys.path.insert(0, 'src')

from rag.vector_store import VectorStore
from rag.query_logic import QueryLogic


def ask_about_cv(cv_text: str, questions: list) -> list:
    """
    Ask questions about a CV.

    Args:
        cv_text: CV content as string
        questions: List of questions (Hebrew or English)

    Returns:
        List of results with answers and sources
    """

    print("📄 Indexing CV...")
    vector_store = VectorStore()
    vector_store.add_cv(cv_text)

    query_logic = QueryLogic(vector_store)

    results = []
    for i, question in enumerate(questions, 1):
        print(f"\n[Q{i}] {question}")
        result = query_logic.answer(question)
        results.append(result)

        print(f"[A{i}] {result['answer'][:200]}...")
        print(f"      Confidence: {result['confidence']:.1%}")

    return results


# Example usage
if __name__ == "__main__":

    # Sample CV
    sample_cv = """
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

    # Questions
    questions = [
        "How many years of experience does John have?",
        "What programming languages does John know?",
        "Did John work at TechCorp?",
        "כמה שנות ניסיון?",  # How many years of experience? (Hebrew)
    ]

    # Get answers
    results = ask_about_cv(sample_cv, questions)

    print("\n" + "="*60)
    print("RESULTS SUMMARY")
    print("="*60)
    for i, result in enumerate(results, 1):
        print(f"\nQ{i}: {result['question']}")
        print(f"Confidence: {result['confidence']:.1%}")
        print(f"Sources: {len(result['sources'])}")
