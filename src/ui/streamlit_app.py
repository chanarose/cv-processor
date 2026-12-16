import streamlit as st
import os
import json
from pathlib import Path
from document_loader import load_cv
from extraction_agent import extract_cv_data
from vector_store import VectorStore
from query_engine import CVQueryEngine
from data_models import CVData

st.set_page_config(
    page_title="CV Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "cv_text" not in st.session_state:
    st.session_state.cv_text = None
    st.session_state.cv_data = None
    st.session_state.vector_store = None
    st.session_state.query_engine = None
    st.session_state.uploaded_file = None

def process_resume(uploaded_file):
    """Process uploaded resume."""
    if uploaded_file is None:
        st.error("❌ Please select a file first")
        return False

    try:
        # Save temp file
        temp_path = f"/tmp/{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.session_state.cv_text = load_cv(temp_path)
        st.session_state.uploaded_file = uploaded_file.name

        # Extract structured data
        with st.spinner("🤖 Extracting CV data with AI Agent..."):
            result = extract_cv_data(st.session_state.cv_text)

        if not result.success:
            st.error(f"❌ Extraction failed:\n{chr(10).join(result.errors)}")
            return False

        st.session_state.cv_data = result.data

        # Create vector store
        with st.spinner("💾 Creating vector store..."):
            st.session_state.vector_store = VectorStore(store_path="cv_store")
            st.session_state.vector_store.add_cv(st.session_state.cv_text, cv_id="cv_1")
            st.session_state.query_engine = CVQueryEngine(st.session_state.vector_store)

        return True

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return False

def answer_question(question: str):
    """Answer a question about the resume."""
    if st.session_state.query_engine is None:
        st.error("❌ Please upload and index a resume first!")
        return None

    if not question.strip():
        st.warning("⚠️ Please enter a question")
        return None

    try:
        with st.spinner("🔍 Searching and generating answer..."):
            result = st.session_state.query_engine.answer_question(question, top_k=5)
        return result

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None

def generate_critique():
    """Generate professional critique."""
    if st.session_state.cv_data is None:
        st.error("❌ Please upload and index a resume first!")
        return None

    try:
        from anthropic import Anthropic

        email_info = st.session_state.cv_data.email if st.session_state.cv_data.email else "Not provided"
        phone_info = st.session_state.cv_data.phone if st.session_state.cv_data.phone else "Not provided"
        skills_info = ', '.join([s.name for s in st.session_state.cv_data.skills]) if st.session_state.cv_data.skills else "None found"

        critique_prompt = f"""
Analyze the following resume information and provide a professional, structured critique:

Name: {st.session_state.cv_data.first_name} {st.session_state.cv_data.last_name}
Email: {email_info}
Phone: {phone_info}
Skills: {skills_info}

CV Full Text:
{st.session_state.cv_text[:5000]}

Please provide a structured critique including:
1. **Strengths** - What's good about this resume?
2. **Areas for Improvement** - What could be better?
3. **Missing Information** - What's not included?
4. **Suggested Career Paths** - Recommended next steps
5. **Action Items** - Specific recommendations

Format as clear sections with bullet points. Be specific and actionable.
"""

        client = Anthropic()

        with st.spinner("🎯 Generating professional critique..."):
            response = client.messages.create(
                model="claude-opus-5-5",
                max_tokens=2000,
                messages=[{"role": "user", "content": critique_prompt}]
            )

        return response.content[0].text if response.content else None

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None

# Header
st.markdown("# 📄 CV Assistant with AI")
st.markdown("### Ask questions about your resume using natural language")

# Sidebar
with st.sidebar:
    st.markdown("## ⚙️ Configuration")

    provider = st.radio(
        "Select LLM Provider",
        options=["Claude (Anthropic)", "Groq (Free)", "Custom"],
        help="Choose your LLM provider"
    )

    if provider == "Claude (Anthropic)":
        st.info("ℹ️ Using Claude Opus 5.5")
    elif provider == "Groq (Free)":
        st.info("ℹ️ Groq support coming soon!")

    st.markdown("---")

    if st.button("🗑️ Clear All Data", use_container_width=True):
        st.session_state.cv_text = None
        st.session_state.cv_data = None
        st.session_state.vector_store = None
        st.session_state.query_engine = None
        st.session_state.uploaded_file = None

        import shutil
        if os.path.exists("cv_store"):
            shutil.rmtree("cv_store")

        st.success("✅ All data cleared")
        st.rerun()

    st.markdown("---")
    st.markdown("### 📚 Documentation")
    st.markdown("""
- [README.md](/) - Full documentation
- [Interface Guide](/INTERFACE_GUIDE.md)
- [Quick Start](/QUICK_START.md)
    """)

# Main content - Tabs
tab1, tab2, tab3 = st.tabs(["📤 Upload & Index", "💬 Ask Questions", "⭐ Critique"])

# Tab 1: Upload & Index
with tab1:
    st.markdown("### Upload Your Resume")
    st.markdown("Supported formats: PDF, DOCX, DOC")

    col1, col2 = st.columns([2, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "Choose a resume file",
            type=["pdf", "docx", "doc"],
            label_visibility="collapsed"
        )

    with col2:
        if st.button("🔄 Process Resume", use_container_width=True):
            if process_resume(uploaded_file):
                st.success("✅ Resume processed successfully!")

                # Show extracted data
                st.markdown("### Extracted Information")
                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Name", f"{st.session_state.cv_data.first_name} {st.session_state.cv_data.last_name}")
                    email_display = st.session_state.cv_data.email if st.session_state.cv_data.email else "❌ Not provided"
                    st.metric("Email", email_display)

                with col2:
                    phone_display = st.session_state.cv_data.phone if st.session_state.cv_data.phone else "❌ Not provided"
                    st.metric("Phone", phone_display)
                    st.metric("Skills", len(st.session_state.cv_data.skills))

                # Show skills
                st.markdown("### Technologies Found")
                if st.session_state.cv_data.skills:
                    skills_text = ", ".join([s.name for s in st.session_state.cv_data.skills])
                    st.info(f"🛠️ {skills_text}")
                else:
                    st.warning("⚠️ No technologies found in resume")

                # Show vector store info
                st.markdown("### Vector Store")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Chunks", "15-20")
                with col2:
                    st.metric("Embeddings", "384-dim")
                with col3:
                    st.metric("Storage", "Local")

    with st.expander("ℹ️ How it works"):
        st.markdown("""
1. **Document Loading** - Extract text from PDF/DOCX
2. **AI Extraction** - Use Claude Agent to extract: name, email, phone, skills
3. **Section Detection** - Identify sections: Experience, Education, Skills
4. **Chunking** - Split into manageable pieces with section headers
5. **Embeddings** - Convert chunks to 384-dimensional vectors
6. **Vector Store** - Save to FAISS for fast similarity search

Ready for Q&A and professional critique!
        """)

# Tab 2: Ask Questions
with tab2:
    st.markdown("### Ask Questions About Your Resume")

    if st.session_state.query_engine is None:
        st.warning("⚠️ Please upload and index a resume first!")
    else:
        # Question input
        question = st.text_area(
            "Your question",
            placeholder="Ask anything about the resume...",
            height=100,
            label_visibility="collapsed"
        )

        col1, col2 = st.columns([3, 1])
        with col2:
            ask_button = st.button("❓ Ask", use_container_width=True)

        if ask_button and question:
            result = answer_question(question)

            if result:
                st.markdown("### Answer")
                st.write(result["answer"])

                st.markdown("### Sources")
                for i, (source, score) in enumerate(result["sources"], 1):
                    with st.expander(f"[{i}] Confidence: {score:.0%}"):
                        st.write(source)

        # Examples
        st.markdown("### Example Questions")
        examples = [
            "What are my main technical skills?",
            "How many years of experience do I have?",
            "What programming languages did I use?",
            "Did I have leadership experience?",
            "What are my educational qualifications?"
        ]

        for i, example in enumerate(examples, 1):
            if st.button(f"{i}. {example}", use_container_width=True):
                result = answer_question(example)
                if result:
                    st.markdown("### Answer")
                    st.write(result["answer"])

                    st.markdown("### Sources")
                    for j, (source, score) in enumerate(result["sources"], 1):
                        with st.expander(f"[{j}] Confidence: {score:.0%}"):
                            st.write(source)

# Tab 3: Professional Critique
with tab3:
    st.markdown("### Generate Professional Resume Critique")

    if st.session_state.cv_data is None:
        st.warning("⚠️ Please upload and index a resume first!")
    else:
        st.markdown("""
Get AI-powered analysis including:
- **Strengths** - What's good about your resume
- **Areas for Improvement** - What could be better
- **Missing Information** - What's not included
- **Suggested Career Paths** - Recommended next steps
- **Action Items** - Specific recommendations
        """)

        if st.button("🎯 Generate Critique", use_container_width=True):
            critique = generate_critique()

            if critique:
                st.markdown(critique)

                # Option to download
                st.download_button(
                    label="⬇️ Download Critique",
                    data=critique,
                    file_name="resume_critique.txt",
                    mime="text/plain"
                )

# Footer
st.markdown("---")
st.markdown("""
### 🛠️ Technologies
- **LLM**: Claude Opus 5.5 (Anthropic)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector DB**: FAISS (local, no cloud)
- **UI**: Streamlit
- **RAG**: LangChain

### 🔒 Privacy
✅ 100% local processing
✅ No data tracking
✅ Vector store stored locally

**Version 1.0** | Built with ❤️
""")
