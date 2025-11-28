#!/bin/bash
# Security Vulnerability Agent - Startup Script for Linux/macOS
# This script sets up and runs the SVA agent

echo "============================================================"
echo "  Security Vulnerability Agent (SVA) - Startup"
echo "============================================================"
echo ""

# Check if Python is installed
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Python found: $PYTHON_VERSION"
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version)
    echo "✓ Python found: $PYTHON_VERSION"
    PYTHON_CMD="python"
else
    echo "✗ Python not found. Please install Python 3.8+"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "Virtual environment not found. Creating..."
    $PYTHON_CMD -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
echo ""
echo "Checking dependencies..."
if pip list | grep -q "fastapi"; then
    echo "✓ Dependencies already installed"
else
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
fi

# Ensure directories exist
echo ""
echo "Checking directories..."
if [ ! -d "reports" ]; then
    mkdir -p reports
    echo "✓ Created reports directory"
fi
if [ ! -d "ltm" ]; then
    mkdir -p ltm
    echo "✓ Created ltm directory"
fi

# Initialize cache if needed
if [ ! -f "ltm/cache.json" ]; then
    echo "[]" > ltm/cache.json
    echo "✓ Initialized LTM cache"
fi

# Start the agent
echo ""
echo "============================================================"
echo "  Starting Security Vulnerability Agent..."
echo "============================================================"
echo ""
echo "Agent will be available at: http://localhost:8000"
echo "Press Ctrl+C to stop the agent"
echo ""

$PYTHON_CMD main.py

