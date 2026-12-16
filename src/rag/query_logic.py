"""
Query Logic - Simple interface for question answering
Takes a question (Hebrew or English) and returns grounded answer based on CV
"""

from typing import List, Tuple, Dict
from rag.vector_store import VectorStore
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


class QueryLogic:
    """Answer questions about CV using retrieval and LLM"""

    def __init__(self, vector_store: VectorStore):
        """
        Initialize with indexed CV.

        Args:
            vector_store: VectorStore with CV already indexed
        """
        self.vector_store = vector_store
        self.client = Anthropic()

    def answer(
        self,
        question: str,
        language: str = "auto"
    ) -> Dict:
        """
        Answer question based on CV.

        Args:
            question: Question in Hebrew or English
            language: "auto", "hebrew", or "english"

        Returns:
            {
                "question": str,
                "answer": str,
                "sources": List[Dict],  # chunks used as sources
                "confidence": float,     # 0-1 based on retrieval quality
            }
        """

        # Step 1: Retrieve relevant chunks (multilingual query)
        chunks = self.vector_store.search(question, k=4)

        if not chunks:
            return {
                "question": question,
                "answer": "לא נמצאה מידע רלוונטי בקורות החיים" if self._is_hebrew(question)
                         else "No relevant information found in CV",
                "sources": [],
                "confidence": 0.0
            }

        # Step 2: Prepare sources
        sources = []
        context_parts = []

        for i, (chunk_text, score) in enumerate(chunks, 1):
            sources.append({
                "rank": i,
                "text": chunk_text[:200],
                "score": float(score)
            })
            context_parts.append(f"[Source {i}]\n{chunk_text}")

        context = "\n\n".join(context_parts)

        # Step 3: Generate answer with Claude
        is_hebrew = self._is_hebrew(question)

        prompt = self._build_prompt(question, context, is_hebrew)

        response = self.client.messages.create(
            model="claude-opus-5-5",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Extract text from response (handle thinking blocks)
        answer = "No answer"
        for block in response.content:
            if hasattr(block, 'text'):
                answer = block.text
                break

        # Calculate confidence from retrieval scores
        avg_score = sum(score for _, score in chunks) / len(chunks)

        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "confidence": float(avg_score)
        }

    def _is_hebrew(self, text: str) -> bool:
        """Check if text contains Hebrew characters"""
        hebrew_range = range(0x0590, 0x05FF)
        return any(ord(c) in hebrew_range for c in text)

    def _build_prompt(self, question: str, context: str, is_hebrew: bool) -> str:
        """Build prompt for Claude"""

        if is_hebrew:
            return f"""קרא את המקורות הבאים ותענה על השאלה בעברית.
אם אין מספיק מידע, אמור זאת בבירור.

שאלה: {question}

מקורות:
{context}

תשובה (בעברית, בעזרת המקורות בלבד):"""
        else:
            return f"""Read the following sources and answer the question in English.
If there is not enough information, state that clearly.

Question: {question}

Sources:
{context}

Answer (in English, based solely on the sources):"""

    def answer_multiple(self, questions: List[str]) -> List[Dict]:
        """Answer multiple questions"""
        return [self.answer(q) for q in questions]
