from anthropic import Anthropic
from vector_store import VectorStore

client = Anthropic()

class CVQueryEngine:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def answer_question(self, question: str, top_k: int = 5) -> dict:
        """Answer a question about the CV using RAG."""
        relevant_chunks = self.vector_store.search(question, k=top_k)

        if not relevant_chunks:
            return {
                "question": question,
                "answer": "No relevant information found in the CV.",
                "sources": []
            }

        context = "\n\n".join([f"[Chunk {i+1}]\n{chunk}"
                               for i, (chunk, _) in enumerate(relevant_chunks)])

        messages = [
            {
                "role": "user",
                "content": f"""Based on the following CV excerpts, answer this question: "{question}"

CV Excerpts:
{context}

Please provide:
1. A direct answer to the question
2. Supporting details from the CV
3. Source references (which chunks the answer comes from)

If you cannot find relevant information, say so clearly."""
            }
        ]

        response = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=2048,
            messages=messages
        )

        answer = response.content[0].text if response.content else "No answer generated"

        return {
            "question": question,
            "answer": answer,
            "sources": [(chunk[:100] + "..." if len(chunk) > 100 else chunk, score)
                       for chunk, score in relevant_chunks]
        }

    def ask_multiple_questions(self, questions: list) -> list:
        """Answer multiple questions about the CV."""
        results = []
        for question in questions:
            result = self.answer_question(question)
            results.append(result)
        return results
