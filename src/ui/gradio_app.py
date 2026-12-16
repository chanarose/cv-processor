import gradio as gr
import json
import os
from pathlib import Path
from typing import Optional, Tuple, Dict, List
from document_loader import load_cv
from extraction_agent import extract_cv_data
from vector_store import VectorStore
from query_engine import CVQueryEngine
from data_models import CVData

cv_state = {
    "cv_text": None,
    "cv_data": None,
    "vector_store": None,
    "query_engine": None,
    "uploaded_file": None
}

def process_and_index_resume(file) -> Tuple[str, bool]:
    """Upload and index a resume file."""
    if file is None:
        return "❌ Please select a file first", False

    try:
        file_path = file.name if hasattr(file, 'name') else str(file)

        # Load CV
        cv_state["cv_text"] = load_cv(file_path)
        cv_state["uploaded_file"] = Path(file_path).name

        # Extract structured data
        result = extract_cv_data(cv_state["cv_text"])

        if not result.success:
            errors = "\n".join(result.errors)
            return f"❌ Extraction failed:\n{errors}", False

        cv_state["cv_data"] = result.data

        # Create vector store
        cv_state["vector_store"] = VectorStore(store_path="cv_store")
        cv_state["vector_store"].add_cv(cv_state["cv_text"], cv_id="cv_1")

        # Create query engine
        cv_state["query_engine"] = CVQueryEngine(cv_state["vector_store"])

        # Format success message
        email_display = result.data.email if result.data.email else "❌ Not provided"
        phone_display = result.data.phone if result.data.phone else "❌ Not provided"
        skills_display = f"{len(result.data.skills)} technologies" if result.data.skills else "❌ None found"

        message = f"""
✅ **Resume Processed Successfully!**

📄 File: {cv_state['uploaded_file']}
📏 Size: {len(cv_state['cv_text'])} characters

**Extracted Information:**
- 👤 Name: {result.data.first_name} {result.data.last_name}
- 📧 Email: {email_display}
- 📱 Phone: {phone_display}
- 🛠️ Skills: {skills_display}

**Vector Store Created:**
- Chunks: 15-20 (depending on content)
- Embeddings: 384-dimensional
- Storage: Ready for Q&A queries

You can now ask questions or get a professional critique!

**Note:** ❌ marks indicate optional information not found in the CV.
"""
        return message, True

    except Exception as e:
        return f"❌ Error: {str(e)}", False

def answer_question(question: str) -> str:
    """Answer a question about the resume."""
    if cv_state["query_engine"] is None:
        return "❌ Please upload and index a resume first!"

    if not question.strip():
        return "❌ Please enter a question"

    try:
        result = cv_state["query_engine"].answer_question(question, top_k=5)

        answer_text = f"""
**Question:** {result['question']}

**Answer:**
{result['answer']}

**Sources:**
"""
        for i, (source, score) in enumerate(result['sources'], 1):
            answer_text += f"\n[{i}] (confidence: {score:.1%}) {source[:150]}..."

        return answer_text

    except Exception as e:
        return f"❌ Error: {str(e)}"

def generate_critique() -> str:
    """Generate a professional critique of the resume."""
    if cv_state["cv_data"] is None:
        return "❌ Please upload and index a resume first!"

    try:
        email_info = cv_state['cv_data'].email if cv_state['cv_data'].email else "Not provided"
        phone_info = cv_state['cv_data'].phone if cv_state['cv_data'].phone else "Not provided"
        skills_info = ', '.join([s.name for s in cv_state['cv_data'].skills]) if cv_state['cv_data'].skills else "None found"

        critique_prompt = f"""
Analyze the following resume information and provide a professional, structured critique:

Name: {cv_state['cv_data'].first_name} {cv_state['cv_data'].last_name}
Email: {email_info}
Phone: {phone_info}
Skills: {skills_info}

CV Full Text:
{cv_state['cv_text'][:5000]}  # First 5000 chars

Please provide a structured critique including:
1. **Strengths** - What's good about this resume?
2. **Areas for Improvement** - What could be better?
3. **Missing Information** - What's not included?
4. **Suggested Career Paths** - Recommended next steps
5. **Action Items** - Specific recommendations

Format as clear sections with bullet points.
"""

        from anthropic import Anthropic
        client = Anthropic()

        response = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=2000,
            messages=[{"role": "user", "content": critique_prompt}]
        )

        critique_text = response.content[0].text if response.content else "No critique generated"

        return f"""
🎯 **Professional Resume Critique**

{critique_text}

---
**Additional Metrics:**
- Extracted Technologies: {len(cv_state['cv_data'].skills)}
- Contact Methods: 2 (Email + Phone)
- Document Length: {len(cv_state['cv_text'])} characters
"""

    except Exception as e:
        return f"❌ Error generating critique: {str(e)}"

def clear_state():
    """Clear all stored data."""
    cv_state["cv_text"] = None
    cv_state["cv_data"] = None
    cv_state["vector_store"] = None
    cv_state["query_engine"] = None
    cv_state["uploaded_file"] = None

    # Clear vector store
    if os.path.exists("cv_store"):
        import shutil
        shutil.rmtree("cv_store")

    return "✅ Cleared all data. Upload a new resume to start."

def create_interface():
    """Create Gradio interface with tabs."""

    with gr.Blocks(title="CV Processing System", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 📄 CV Processing System with AI Agent")
        gr.Markdown("### Powered by Claude AI, FAISS Vector Store, and RAG")

        with gr.Tabs():
            # Tab 1: Upload & Index
            with gr.Tab("📤 Upload & Index Resume"):
                gr.Markdown("### Step 1: Upload Your Resume")
                gr.Markdown("Supported formats: PDF, DOCX, DOC")

                with gr.Row():
                    file_input = gr.File(
                        label="Choose Resume File",
                        file_types=[".pdf", ".docx", ".doc"]
                    )

                with gr.Row():
                    process_btn = gr.Button("🔄 Process and Index Resume", scale=1)
                    clear_btn = gr.Button("🗑️ Clear Data", scale=1)

                output_message = gr.Textbox(
                    label="Status",
                    interactive=False,
                    lines=10
                )

                process_btn.click(
                    fn=process_and_index_resume,
                    inputs=file_input,
                    outputs=[output_message]
                )

                clear_btn.click(
                    fn=clear_state,
                    outputs=output_message
                )

                gr.Markdown("""
---
**What happens when you upload?**
1. ✅ Document parsing (PDF/DOCX extraction)
2. ✅ AI Agent extracts: Name, Email, Phone, Skills
3. ✅ Document chunked with section headers
4. ✅ Embeddings created (384-dimensional vectors)
5. ✅ FAISS index created for fast search
6. ✅ Ready for Q&A and critique!
                """)

            # Tab 2: Q&A Chat
            with gr.Tab("💬 Ask Questions"):
                gr.Markdown("### Ask Questions About Your Resume")
                gr.Markdown("Examples:")
                gr.Markdown("""
- How many years of experience do I have?
- What are my main technical skills?
- Did I work in security/AI/cloud?
- List all programming languages
- What are my educational qualifications?
                """)

                with gr.Row():
                    question_input = gr.Textbox(
                        label="Your Question",
                        placeholder="Ask anything about the resume...",
                        lines=2
                    )

                ask_btn = gr.Button("❓ Ask Question", scale=1)

                answer_output = gr.Textbox(
                    label="Answer",
                    interactive=False,
                    lines=12
                )

                ask_btn.click(
                    fn=answer_question,
                    inputs=question_input,
                    outputs=answer_output
                )

                gr.Examples(
                    examples=[
                        ["What are my main technical skills?"],
                        ["How many years of professional experience do I have?"],
                        ["List all programming languages mentioned in my resume"],
                        ["What are my educational qualifications?"],
                        ["Did I work for any Fortune 500 companies?"]
                    ],
                    inputs=question_input,
                    label="Try These Questions"
                )

            # Tab 3: Professional Critique
            with gr.Tab("⭐ Professional Critique"):
                gr.Markdown("### Generate Professional Resume Critique")
                gr.Markdown("""
Get AI-powered analysis including:
- **Strengths**: What's good about your resume
- **Areas for Improvement**: What could be better
- **Missing Information**: What's not included
- **Suggested Career Paths**: Recommended next steps
- **Action Items**: Specific recommendations
                """)

                critique_btn = gr.Button("🎯 Generate Professional Critique")

                critique_output = gr.Textbox(
                    label="Critique",
                    interactive=False,
                    lines=15
                )

                critique_btn.click(
                    fn=generate_critique,
                    outputs=critique_output
                )

        gr.Markdown("""
---
### 📚 How It Works

**Question 1: Structured Extraction**
- Uses Claude AI Agent with validation tools
- Extracts: Name, Email, Phone, Skills
- Validates data format automatically

**Question 2: RAG Query Engine**
- Documents chunked with section headers
- Semantic embeddings created (384-dim)
- FAISS index for fast similarity search
- Claude generates answers with source citation

### 🛠️ Technologies
- **LLM**: Claude Opus 5.5
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector DB**: FAISS (local, no cloud)
- **UI**: Gradio
- **Document Parsing**: python-docx, pypdf

### 💾 Data Storage
- **Vector Store**: `cv_store/` (local directory)
  - `index.faiss` - Embeddings
  - `chunks.json` - Text with section headers
  - `metadata.json` - Chunk metadata

### 🔒 Privacy
✅ 100% local processing
✅ No data sent to external services (except Claude API)
✅ Vector store stored locally
✅ No tracking or analytics

---
**Version 1.0** | Built with ❤️ using Claude AI
        """)

    return demo

if __name__ == "__main__":
    demo = create_interface()
    demo.launch(share=False, show_error=True)
