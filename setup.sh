#!/bin/bash

# LLaVA Metadata Generator - Quick Start Script
# This script sets up the virtual environment and installs dependencies

set -e  # Exit on error

echo "=================================="
echo "LLaVA Metadata Generator Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists. Skipping creation."
else
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed"

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p uploads
mkdir -p static
echo "✅ Directories created"

# Check if static/index.html exists
if [ ! -f "static/index.html" ]; then
    echo "⚠️  Warning: static/index.html not found. Make sure to copy it."
fi

echo ""
echo "=================================="
echo "Setup Complete! 🎉"
echo "=================================="
echo ""
echo "To start the application:"
echo "  1. Activate the virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Run the application:"
echo "     python app.py"
echo ""
echo "  3. Open your browser to:"
echo "     http://localhost:5000"
echo ""
echo "=================================="
echo ""
echo "📝 Note: The current implementation uses a placeholder."
echo "   See PRODUCTION_SETUP.md to integrate the real LLaVA model."
echo ""
