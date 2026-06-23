#!/bin/bash

# FitBuddy AI Agent - Setup Script
# This script helps set up the FitBuddy application

set -e

echo "=========================================="
echo "FitBuddy AI Agent - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "✓ Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "  Python version: $python_version"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "✓ Creating virtual environment..."
    python3 -m venv venv
    echo "  Virtual environment created at ./venv"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate
echo "  Virtual environment activated"
echo ""

# Install dependencies
echo "✓ Installing Python dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt
echo "  Dependencies installed successfully"
echo ""

# Check for .env file
echo "✓ Checking environment configuration..."
if [ ! -f ".env" ]; then
    echo "  Creating .env from template..."
    cp .env.example .env
    echo "  ⚠ Please edit .env and add your API keys:"
    echo "    - GROQ_API_KEY"
    echo "    - API_NINJAS_API_KEY"
    echo "    - JWT_SECRET_KEY (change for production)"
else
    echo "  .env file already exists"
fi
echo ""

# Initialize database
echo "✓ Initializing database..."
python3 << 'EOF'
from database import Base, engine
Base.metadata.create_all(bind=engine)
print("  Database initialized successfully")
EOF
echo ""

echo "=========================================="
echo "Setup Complete! 🎉"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your API keys:"
echo "   - GROQ_API_KEY (from https://console.groq.com)"
echo "   - API_NINJAS_API_KEY (from https://api-ninjas.com)"
echo ""
echo "2. Start the backend server:"
echo "   uvicorn main:app --reload"
echo ""
echo "3. In another terminal, start a simple HTTP server for frontend:"
echo "   python -m http.server 8080"
echo ""
echo "4. Open your browser and visit:"
echo "   http://localhost:8080/index.html"
echo ""
echo "Happy fitness coaching! 💪"
echo ""
