"""
Quick test script to verify the API and all components are working
Run this to test the CV processing system without uploading files
"""

import os
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_imports():
    """Test that all required modules can be imported."""
    print_section("Testing Imports")

    modules_to_test = [
        ("anthropic", "Anthropic SDK"),
        ("flask", "Flask"),
        ("flask_cors", "Flask CORS"),
        ("pydantic", "Pydantic"),
        ("faiss", "FAISS"),
        ("sentence_transformers", "Sentence Transformers"),
        ("pypdf", "PyPDF"),
        ("docx", "Python-DOCX"),
    ]

    all_ok = True
    for module, name in modules_to_test:
        try:
            __import__(module)
            print(f"✅ {name:30} imported successfully")
        except ImportError as e:
            print(f"❌ {name:30} import failed: {e}")
            all_ok = False

    return all_ok


def test_internal_modules():
    """Test internal module imports."""
    print_section("Testing Internal Modules")

    try:
        from agent.extraction_agent import extract_cv_data
        print("✅ extraction_agent imported successfully")
    except Exception as e:
        print(f"❌ extraction_agent import failed: {e}")
        return False

    try:
        from rag.vector_store import VectorStore
        print("✅ vector_store imported successfully")
    except Exception as e:
        print(f"❌ vector_store import failed: {e}")
        return False

    try:
        from rag.query_engine import CVQueryEngine
        print("✅ query_engine imported successfully")
    except Exception as e:
        print(f"❌ query_engine import failed: {e}")
        return False

    try:
        from utils.data_models import CVData
        print("✅ data_models imported successfully")
    except Exception as e:
        print(f"❌ data_models import failed: {e}")
        return False

    try:
        from utils.document_loader import load_cv
        print("✅ document_loader imported successfully")
    except Exception as e:
        print(f"❌ document_loader import failed: {e}")
        return False

    try:
        from utils.config import LLM_CONFIG, EMBEDDING_CONFIG, VECTOR_STORE_CONFIG
        print("✅ config imported successfully")
    except Exception as e:
        print(f"❌ config import failed: {e}")
        return False

    return True


def test_environment():
    """Test environment configuration."""
    print_section("Testing Environment")

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if api_key:
        # Show first 10 chars and last 4 for security
        masked_key = f"{api_key[:10]}...{api_key[-4:]}"
        print(f"✅ ANTHROPIC_API_KEY is set: {masked_key}")
    else:
        print(f"❌ ANTHROPIC_API_KEY not set")
        print("   Set it with: set ANTHROPIC_API_KEY=sk-ant-...")
        return False

    return True


def test_api_app():
    """Test that the Flask app can be instantiated."""
    print_section("Testing Flask API")

    try:
        from api.app import app
        print("✅ Flask app imported successfully")

        # Check endpoints exist
        endpoints = {
            '/api/health': 'GET',
            '/api/upload': 'POST',
            '/api/cv': 'GET',
            '/api/ask': 'POST',
            '/api/clear': 'POST',
        }

        for rule in app.url_map.iter_rules():
            endpoint = str(rule)
            if endpoint in endpoints:
                print(f"✅ Endpoint {endpoint:20} registered")

        return True
    except Exception as e:
        print(f"❌ Flask app test failed: {e}")
        return False


def test_data_models():
    """Test that Pydantic models work correctly."""
    print_section("Testing Data Models")

    try:
        from utils.data_models import CVData, Skill, ExtractionResult

        # Test valid CV data
        skill = Skill(name="Python", proficiency="Expert")
        print(f"✅ Skill model works: {skill.name} ({skill.proficiency})")

        cv_data = CVData(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            phone="+1234567890",
            skills=[skill]
        )
        print(f"✅ CVData model works: {cv_data.first_name} {cv_data.last_name}")

        # Test with missing optional fields
        cv_data2 = CVData(
            first_name="Jane",
            last_name="Smith"
            # email, phone, and skills are optional
        )
        print(f"✅ Optional fields work: {cv_data2.first_name} has email={cv_data2.email}")

        return True
    except Exception as e:
        print(f"❌ Data model test failed: {e}")
        return False


def print_config():
    """Print system configuration."""
    print_section("System Configuration")

    try:
        from utils.config import LLM_CONFIG, EMBEDDING_CONFIG, VECTOR_STORE_CONFIG, RAG_CONFIG

        print("🤖 LLM Configuration:")
        print(f"   Model: {LLM_CONFIG.get('model', 'N/A')}")
        print(f"   Temperature: {LLM_CONFIG.get('temperature', 'N/A')}")

        print("\n📊 Embedding Configuration:")
        print(f"   Model: {EMBEDDING_CONFIG.get('model_name', 'N/A')}")
        print(f"   Device: {EMBEDDING_CONFIG.get('device', 'N/A')}")

        print("\n💾 Vector Store Configuration:")
        print(f"   Type: {VECTOR_STORE_CONFIG.get('type', 'N/A')}")
        print(f"   Path: {VECTOR_STORE_CONFIG.get('store_path', 'N/A')}")
        print(f"   Top-K: {VECTOR_STORE_CONFIG.get('top_k_retrieve', 'N/A')}")

        print("\n🔗 RAG Configuration:")
        print(f"   Retrieval Method: {RAG_CONFIG.get('retrieval_method', 'N/A')}")
        print(f"   Top-K: {RAG_CONFIG.get('top_k', 'N/A')}")

    except Exception as e:
        print(f"❌ Could not load configuration: {e}")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("  CV ASSISTANT - SYSTEM TEST")
    print("="*60)
    print(f"\nPython: {sys.version}")
    print(f"Platform: {sys.platform}")

    results = {
        "Environment": test_environment(),
        "Dependencies": test_imports(),
        "Internal Modules": test_internal_modules(),
        "Data Models": test_data_models(),
        "Flask API": test_api_app(),
    }

    print_config()

    # Summary
    print_section("Test Summary")

    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status:10} {test_name}")

    all_passed = all(results.values())

    print("\n" + "="*60)
    if all_passed:
        print("  ✅ ALL TESTS PASSED - System is ready!")
        print("\n  Next steps:")
        print("  1. Run the backend: python src/api/app.py")
        print("  2. Open the dashboard in your browser")
        print("  3. Upload a CV and start asking questions!")
    else:
        print("  ❌ SOME TESTS FAILED - Check errors above")
        print("\n  To fix:")
        print("  1. Run: pip install -r requirements.txt")
        print("  2. Set: set ANTHROPIC_API_KEY=sk-ant-...")
        print("  3. Run this test again")
    print("="*60 + "\n")

    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
