from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="cv-processor",
    version="1.0.0",
    author="Claude Haiku",
    description="AI-powered CV processing system with structured extraction, RAG, and critique",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/chanarose/cv-processor",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Office/Business",
    ],
    python_requires=">=3.9",
    install_requires=[
        "anthropic>=0.42.0",
        "python-docx>=0.8.11",
        "pypdf>=4.0.0",
        "sentence-transformers>=2.2.2",
        "faiss-cpu>=1.7.4",
        "numpy>=1.24.0",
        "pydantic>=2.0.0",
        "python-dotenv>=1.0.0",
        "flask>=2.3.0",
        "flask-cors>=4.0.0",
    ],
    extras_require={
        "ui": [
            "gradio>=4.0.0",
            "streamlit>=1.0.0",
        ],
        "api": [
            "flask>=2.3.0",
            "flask-cors>=4.0.0",
        ],
        "dev": [
            "pytest>=7.0",
            "black>=22.0",
            "flake8>=4.0",
        ],
    },
)
