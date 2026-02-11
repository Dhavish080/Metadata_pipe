# Production Setup Guide

## Moving from Placeholder to Real LLaVA Model

The current implementation uses a placeholder. Here's how to integrate the actual LLaVA model:

### Option 1: Using mlx-vlm (Recommended for M2)

1. **Install mlx-vlm:**
```bash
pip install mlx-vlm
```

2. **Update model_handler.py:**

Replace the placeholder code with:

```python
from mlx_vlm import load, generate
from mlx_vlm.utils import load_image

class LLaVAHandler:
    def __init__(self, model_name="mlx-community/llava-1.5-7b-4bit"):
        self.model_name = model_name
        self.model = None
        self.processor = None
        
    def load_model(self):
        self.model, self.processor = load(self.model_name)
        print(f"Model {self.model_name} loaded successfully!")
        
    def generate_metadata(self, image_path):
        image = load_image(image_path)
        
        prompt = """Analyze this artwork and provide:
1. A concise, descriptive title (max 10 words)
2. A brief description (2-3 sentences)
3. The category (painting, sculpture, photograph, drawing, print, coin, or other)

Format your response as JSON:
{
  "title": "...",
  "description": "...",
  "category": "..."
}"""
        
        response = generate(
            self.model,
            self.processor,
            image,
            prompt,
            max_tokens=256,
            temperature=0.7
        )
        
        return self._parse_response(response)
```

### Option 2: Using Transformers with MLX Backend

```bash
pip install transformers accelerate
```

### Option 3: Using llama.cpp with LLaVA

For maximum performance on M2:

```bash
# Clone llama.cpp
git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp

# Build with Metal support (for M2)
make LLAMA_METAL=1

# Download quantized LLaVA model
./examples/llava/download-model.sh
```

Then use Python bindings:
```bash
pip install llama-cpp-python
```

## Model Recommendations

### For M2 MacBook (16GB RAM):
- **llava-1.5-7b-4bit**: Best balance of speed and quality
- **llava-v1.6-mistral-7b-4bit**: Better reasoning, slightly slower

### For M2 MacBook (24GB+ RAM):
- **llava-1.5-13b-4bit**: Higher quality outputs
- **llava-v1.6-34b-4bit**: Best quality, slower

## Performance Optimization

### 1. Model Quantization
Use 4-bit quantized models for faster inference:
```python
model_name = "mlx-community/llava-1.5-7b-4bit"
```

### 2. Batch Processing
If processing multiple images:
```python
# Process images in batches
batch_size = 4
for i in range(0, len(images), batch_size):
    batch = images[i:i+batch_size]
    results = model.generate_batch(batch, prompts)
```

### 3. Caching
Cache model in memory on app startup:
```python
# In app.py, before app.run()
model_handler = get_model_handler()
```

## Production Deployment

### 1. Environment Variables
Create a `.env` file:
```
MODEL_NAME=mlx-community/llava-1.5-7b-4bit
MAX_FILE_SIZE=16777216
UPLOAD_FOLDER=./uploads
DEBUG=False
```

### 2. Use Gunicorn for Production
```bash
pip install gunicorn

# Run with multiple workers
gunicorn -w 1 -b 0.0.0.0:5000 app:app
```

Note: Use only 1 worker since model is memory-intensive

### 3. Add Request Validation
```python
# Add rate limiting
from flask_limiter import Limiter

limiter = Limiter(app, default_limits=["10 per minute"])

@app.route('/generate-metadata', methods=['POST'])
@limiter.limit("5 per minute")
def generate_metadata():
    # ... existing code
```

### 4. Error Handling
```python
# Add comprehensive logging
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Server Error: {error}")
    return jsonify({'error': 'Internal server error'}), 500
```

## Testing

### Unit Tests
```bash
pip install pytest

# Create tests/test_model.py
pytest tests/
```

### Load Testing
```bash
pip install locust

# Test concurrent requests
locust -f locustfile.py
```

## Monitoring

### Memory Usage
```python
import psutil
import os

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024  # MB

@app.route('/stats')
def stats():
    return jsonify({
        'memory_mb': get_memory_usage(),
        'model_loaded': _model_handler is not None
    })
```

## Troubleshooting

### Model Download Issues
```bash
# Set HuggingFace cache directory
export HF_HOME=/path/to/cache

# Download model manually
from huggingface_hub import snapshot_download
snapshot_download("mlx-community/llava-1.5-7b-4bit")
```

### Out of Memory
- Use 4-bit quantized models
- Reduce max_tokens
- Process smaller images (resize to 512x512)
- Clear model cache between requests

### Slow Inference
- Enable MLX Metal acceleration
- Use smaller model (7B instead of 13B)
- Optimize prompt length
- Pre-load model on startup

## Next Steps

1. Replace placeholder in `model_handler.py` with real implementation
2. Test with various artwork images
3. Fine-tune prompt for better categorization
4. Add support for multiple languages
5. Implement result caching for similar images
6. Add confidence scores to metadata
