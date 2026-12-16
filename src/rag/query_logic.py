"""
Query Logic - Simple interface for question answering
Takes a question (Hebrew or English) and returns grounded answer based on CV

Hybrid retrieval:
- Tier 1: Extracted data (direct contact/skills queries)
- Tier 2: RAG/FAISS (semantic/context queries)
"""

from typing import List, Tuple, Dict, Optional
from rag.vector_store import VectorStore
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


class QueryLogic:
    """Answer questions about CV using hybrid retrieval and LLM"""

    def __init__(self, vector_store: VectorStore, extracted_data: Optional[Dict] = None):
        """
        Initialize with indexed CV and optional extracted data.

        Args:
            vector_store: VectorStore with CV already indexed
            extracted_data: Optional extracted CVData (for direct queries)
        """
        self.vector_store = vector_store
        self.extracted_data = extracted_data
        self.client = Anthropic()

    def _try_extracted_data_answer(self, question: str) -> Optional[str]:
        """
        Tier 1: Try to answer from extracted structured data (direct queries).
        Returns answer if found, None if question requires RAG.
        """
        if not self.extracted_data:
            return None

        question_lower = question.lower()
        is_hebrew = self._is_hebrew(question)

        # Check for email query
        if any(word in question_lower for word in ["email", "אימייל", "כתובת אימייל"]):
            if self.extracted_data.get("email"):
                return self.extracted_data["email"]

        # Check for phone query
        if any(word in question_lower for word in ["phone", "טלפון", "מספר טלפון", "פון"]):
            if self.extracted_data.get("phone"):
                return self.extracted_data["phone"]

        # Check for name query
        if any(word in question_lower for word in ["name", "שם", "who is", "מי"]):
            first = self.extracted_data.get("first_name", "")
            last = self.extracted_data.get("last_name", "")
            if first or last:
                return f"{first} {last}".strip()

        # Check for skills query
        if any(word in question_lower for word in ["skill", "כישור", "technology", "tools", "programming"]):
            skills = self.extracted_data.get("skills", [])
            if skills:
                skill_names = [s.get("name") if isinstance(s, dict) else str(s) for s in skills]
                if is_hebrew:
                    return f"כישורים: {', '.join(skill_names)}"
                else:
                    return f"Skills: {', '.join(skill_names)}"

        return None

    def answer(
        self,
        question: str,
        language: str = "auto"
    ) -> Dict:
        """
        Answer question based on CV using hybrid retrieval.

        Tier 1: Try extracted data first (direct contact/skills queries)
        Tier 2: Fall back to RAG/FAISS (semantic/context queries)

        Args:
            question: Question in Hebrew or English
            language: "auto", "hebrew", or "english"

        Returns:
            {
                "question": str,
                "answer": str,           # Short, direct answer only
                "sources": List[Dict]    # chunks used as sources (or "extracted")
            }
        """

        # Tier 1: Try extracted data first
        direct_answer = self._try_extracted_data_answer(question)
        if direct_answer:
            return {
                "question": question,
                "answer": direct_answer,
                "sources": [{"type": "extracted_data", "source": "structured fields"}]
            }

        # Tier 2: Retrieve relevant chunks from RAG (multilingual query)
        chunks = self.vector_store.search(question, k=4)

        if not chunks:
            return {
                "question": question,
                "answer": "לא נמצאה מידע רלוונטי בקורות החיים" if self._is_hebrew(question)
                         else "No relevant information found in CV",
                "sources": []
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

        return {
            "question": question,
            "answer": answer,
            "sources": sources
        }

    def _is_hebrew(self, text: str) -> bool:
        """Check if text contains Hebrew characters"""
        hebrew_range = range(0x0590, 0x05FF)
        return any(ord(c) in hebrew_range for c in text)

    def _build_prompt(self, question: str, context: str, is_hebrew: bool) -> str:
        """Build prompt for Claude"""

        if is_hebrew:
            return f"""קרא את המקורות הבאים ותענה על השאלה בעברית בתשובה קצרה וישירה בלבד.
לא צריך הסברים נוספים, התשובה צריכה להיות למה שנשאלו בדיוק.
אם אין מספיק מידע, אמור זאת בבירור.

שאלה: {question}

מקורות:
{context}

תשובה (בעברית, קצרה וישירה בלבד):"""
        else:
            return f"""Read the following sources and answer the question in English with a short, direct answer only.
No extra explanations, the answer should be exactly what was asked.
If there is not enough information, state that clearly.

Question: {question}

Sources:
{context}

Answer (in English, short and direct only):"""

    def answer_multiple(self, questions: List[str]) -> List[Dict]:
        """Answer multiple questions"""
        return [self.answer(q) for q in questions]
