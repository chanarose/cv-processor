#!/bin/bash

# Run the CV Assistant API

echo "Starting CV Assistant API..."
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Check if ANTHROPIC_API_KEY is set
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "Warning: ANTHROPIC_API_KEY environment variable not set"
    echo "Please set it before running the API:"
    echo "  export ANTHROPIC_API_KEY=sk-ant-..."
    echo ""
fi

# Install requirements if needed
echo "Checking dependencies..."
if ! python3 -c "import flask" 2>/dev/null; then
    echo "Installing requirements..."
    pip install -r requirements.txt
fi

echo ""
echo "Starting Flask server..."
echo ""

cd src/api
python3 app.py
