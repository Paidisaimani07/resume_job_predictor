#!/bin/bash

# Resume Job Predictor - Linux/Mac Startup Script

echo ""
echo "╔════════════════════════════════════════╗"
echo "║  Resume Job Predictor - Starting...   ║"
echo "╚════════════════════════════════════════╝"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    echo "Please install Python 3 from https://www.python.org/"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Check if requirements are installed
echo "📦 Checking dependencies..."
if ! python3 -m pip show flask &> /dev/null; then
    echo "⚠️  Installing dependencies..."
    python3 -m pip install -r requirements.txt
fi
echo "✅ Dependencies ready"
echo ""

# Create uploads folder
mkdir -p uploads
echo "✅ Uploads folder ready"
echo ""

# Start the app
echo "🚀 Starting Resume Job Predictor..."
echo ""
echo "📍 The app will be available at: http://localhost:5000"
echo "📍 Press Ctrl+C to stop the server"
echo ""

python3 app.py
