"""
Flask API for CV Processing System
Integrates extraction agent and RAG query engine with file upload
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import tempfile
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', '.env'))

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agent.extraction_agent import extract_cv_data
from rag.vector_store import VectorStore
from rag.query_engine import CVQueryEngine
from utils.document_loader import load_cv
from utils.data_models import CVData

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Global state for current CV
current_cv = {
    'data': None,
    'raw_text': None,
    'vector_store': None,
    'query_engine': None,
    'uploaded_at': None,
    'filename': None
}


def allowed_file(filename):
    """Check if file has allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def initialize_vector_store(cv_text):
    """Initialize vector store with CV text."""
    vector_store = VectorStore(model_name="all-MiniLM-L6-v2")
    vector_store.add_cv(cv_text)
    query_engine = CVQueryEngine(vector_store)
    return vector_store, query_engine


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'cv_loaded': current_cv['data'] is not None
    })


@app.route('/api/upload', methods=['POST'])
def upload_cv():
    """
    Upload and process CV file.
    Returns extracted CV data and initializes vector store.
    """
    try:
        # Validate file presence
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({
                'error': f'File type not allowed. Supported: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400

        # Save file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            # Load CV text from file
            cv_text = load_cv(filepath)

            if not cv_text or len(cv_text.strip()) < 100:
                return jsonify({
                    'error': 'File appears to be empty or too small to process'
                }), 400

            # Extract structured data using AI agent
            extraction_result = extract_cv_data(cv_text)

            if not extraction_result.success:
                return jsonify({
                    'error': 'Failed to extract CV data',
                    'details': extraction_result.errors
                }), 400

            # Initialize vector store
            vector_store, query_engine = initialize_vector_store(cv_text)

            # Update global state
            current_cv['data'] = extraction_result.data
            current_cv['raw_text'] = cv_text
            current_cv['vector_store'] = vector_store
            current_cv['query_engine'] = query_engine
            current_cv['uploaded_at'] = datetime.now().isoformat()
            current_cv['filename'] = filename

            # Prepare response
            cv_data_dict = {
                'first_name': extraction_result.data.first_name,
                'last_name': extraction_result.data.last_name,
                'email': extraction_result.data.email or 'Not provided',
                'phone': extraction_result.data.phone or 'Not provided',
                'skills': [
                    {'name': skill.name, 'proficiency': skill.proficiency}
                    for skill in extraction_result.data.skills
                ],
                'uploaded_at': current_cv['uploaded_at'],
                'filename': filename
            }

            return jsonify({
                'success': True,
                'message': 'CV uploaded and processed successfully',
                'data': cv_data_dict
            }), 200

        finally:
            # Clean up temp file
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except:
                    pass

    except Exception as e:
        return jsonify({
            'error': 'Internal server error',
            'details': str(e)
        }), 500


@app.route('/api/cv', methods=['GET'])
def get_cv():
    """Get current CV data."""
    if current_cv['data'] is None:
        return jsonify({
            'error': 'No CV uploaded yet',
            'has_cv': False
        }), 404

    cv_data_dict = {
        'first_name': current_cv['data'].first_name,
        'last_name': current_cv['data'].last_name,
        'email': current_cv['data'].email or 'Not provided',
        'phone': current_cv['data'].phone or 'Not provided',
        'skills': [
            {'name': skill.name, 'proficiency': skill.proficiency}
            for skill in current_cv['data'].skills
        ],
        'uploaded_at': current_cv['uploaded_at'],
        'filename': current_cv['filename']
    }

    return jsonify({
        'success': True,
        'has_cv': True,
        'data': cv_data_dict
    }), 200


@app.route('/api/ask', methods=['POST'])
def ask_question():
    """
    Ask a question about the CV.
    Returns answer with source citations.
    """
    if current_cv['data'] is None:
        return jsonify({
            'error': 'No CV uploaded. Please upload a CV first.',
            'has_cv': False
        }), 404

    try:
        data = request.get_json()

        if not data or 'question' not in data:
            return jsonify({'error': 'Question not provided'}), 400

        question = data.get('question', '').strip()

        if not question or len(question) < 3:
            return jsonify({'error': 'Question too short'}), 400

        if len(question) > 500:
            return jsonify({'error': 'Question too long (max 500 chars)'}), 400

        # Query using RAG engine
        result = current_cv['query_engine'].answer_question(question)

        # Format sources
        sources = []
        for chunk, similarity_score in result.get('sources', []):
            # Remove section header prefix for display
            clean_chunk = chunk.replace('[Experience]\n', '').replace('[Skills]\n', '')
            clean_chunk = clean_chunk[:150] + '...' if len(clean_chunk) > 150 else clean_chunk

            sources.append({
                'text': clean_chunk,
                'confidence': round(similarity_score * 100, 1)
            })

        return jsonify({
            'success': True,
            'question': question,
            'answer': result['answer'],
            'sources': sources,
            'source_count': len(sources)
        }), 200

    except Exception as e:
        return jsonify({
            'error': 'Failed to answer question',
            'details': str(e)
        }), 500


@app.route('/api/clear', methods=['POST'])
def clear_cv():
    """Clear current CV from memory."""
    global current_cv

    current_cv = {
        'data': None,
        'raw_text': None,
        'vector_store': None,
        'query_engine': None,
        'uploaded_at': None,
        'filename': None
    }

    return jsonify({
        'success': True,
        'message': 'CV cleared successfully'
    }), 200


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error."""
    return jsonify({
        'error': 'File too large',
        'max_size_mb': MAX_FILE_SIZE / (1024 * 1024)
    }), 413


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        'error': 'Internal server error',
        'details': str(error)
    }), 500


if __name__ == '__main__':
    # Validate environment
    if not os.getenv('ANTHROPIC_API_KEY'):
        print('⚠️ Warning: ANTHROPIC_API_KEY not set')

    print('🚀 Starting CV Assistant API...')
    print(f'📁 Upload folder: {app.config["UPLOAD_FOLDER"]}')
    print(f'📦 Max file size: {MAX_FILE_SIZE / (1024 * 1024)} MB')
    print(f'🌐 Server running on http://localhost:5000')
    print('📚 Available endpoints:')
    print('   POST /api/upload - Upload and process CV')
    print('   GET  /api/cv - Get current CV data')
    print('   POST /api/ask - Ask a question about CV')
    print('   POST /api/clear - Clear CV')
    print('   GET  /api/health - Health check')

    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
