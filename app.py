"""
Flask Backend for LLaVA Metadata Generator
Handles image uploads and model inference
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from pathlib import Path
from model_handler import get_model_handler

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = Path('uploads')
STATIC_FOLDER = Path('static')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create necessary directories
UPLOAD_FOLDER.mkdir(exist_ok=True)
STATIC_FOLDER.mkdir(exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the main HTML interface"""
    return send_from_directory('static', 'index.html')


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model': 'LLaVA-7B',
        'ready': True
    })


@app.route('/generate-metadata', methods=['POST'])
def generate_metadata():
    """
    Generate metadata from uploaded image
    
    Expected: multipart/form-data with 'image' file
    Returns: JSON with title, description, category
    """
    # Validate request
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({
            'error': f'Invalid file type. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'
        }), 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = UPLOAD_FOLDER / filename
        file.save(filepath)
        
        # Generate metadata using LLaVA
        model_handler = get_model_handler()
        metadata = model_handler.generate_metadata(str(filepath))
        
        # Clean up uploaded file
        filepath.unlink()
        
        return jsonify({
            'success': True,
            'metadata': metadata
        })
        
    except Exception as e:
        # Clean up file if it exists
        if filepath.exists():
            filepath.unlink()
        
        return jsonify({
            'error': f'Failed to generate metadata: {str(e)}'
        }), 500


@app.route('/categories', methods=['GET'])
def get_categories():
    """Get available artifact categories"""
    categories = [
        'painting',
        'sculpture',
        'photograph',
        'drawing',
        'print',
        'coin',
        'ceramic',
        'textile',
        'jewelry',
        'furniture',
        'other'
    ]
    return jsonify({'categories': categories})


if __name__ == '__main__':
    print("=" * 50)
    print("LLaVA Metadata Generator")
    print("=" * 50)
    print(f"Upload folder: {UPLOAD_FOLDER.absolute()}")
    print(f"Max file size: {MAX_FILE_SIZE / (1024*1024)}MB")
    print(f"Allowed formats: {', '.join(ALLOWED_EXTENSIONS)}")
    print("=" * 50)
    print("\nStarting server...")
    print("Access the app at: http://localhost:5001")
    print("\nPress CTRL+C to stop the server")
    print("=" * 50)
    
    # Initialize model on startup
    print("\nInitializing model...")
    get_model_handler()
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5001)
