# LLaVA Metadata Generator

A lightweight image metadata generator using LLaVA on Apple Silicon (M2).

## Project Structure
```
llava-metadata-generator/
├── venv/                  # Virtual environment
├── app.py                 # Flask backend
├── model_handler.py       # LLaVA model loader and inference
├── requirements.txt       # Python dependencies
├── static/
│   └── index.html        # Simple web interface
└── uploads/              # Temporary image storage
```

## Setup Instructions

### 1. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

### 4. Access the Interface
Open your browser and go to: `http://localhost:5000`

## How It Works

1. User uploads an image through the web interface
2. Backend receives the image and saves it temporarily
3. LLaVA model processes the image with a pre-configured prompt
4. Model generates title, description, and category
5. Results are returned as JSON to the frontend

## Requirements

- Python 3.10+
- macOS with Apple Silicon (M2/M3)
- 16GB+ RAM recommended
- ~5GB disk space for model weights

## API Endpoint

**POST /generate-metadata**
- Input: Image file (multipart/form-data)
- Output: JSON with title, description, category

Example response:
```json
{
  "title": "Sunset Over Mountains",
  "description": "A vibrant landscape painting featuring warm orange and pink hues across a mountainous horizon",
  "category": "painting"
}
```
