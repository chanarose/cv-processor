import os
from pathlib import Path
from typing import Optional
import pypdf
from docx import Document

def load_pdf(file_path: str) -> str:
    """Extract text from PDF file."""
    text = []
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = pypdf.PdfReader(file)
            for page in pdf_reader.pages:
                text.append(page.extract_text())
        return '\n'.join(text)
    except Exception as e:
        raise ValueError(f"Failed to load PDF: {str(e)}")

def load_docx(file_path: str) -> str:
    """Extract text from DOCX file."""
    text = []
    try:
        doc = Document(file_path)
        for para in doc.paragraphs:
            text.append(para.text)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text.append(cell.text)
        return '\n'.join(text)
    except Exception as e:
        raise ValueError(f"Failed to load DOCX: {str(e)}")

def load_cv(file_path: str) -> str:
    """Load CV from PDF or DOCX file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    file_ext = Path(file_path).suffix.lower()

    if file_ext == '.pdf':
        return load_pdf(file_path)
    elif file_ext in ['.docx', '.doc']:
        return load_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_ext}")
