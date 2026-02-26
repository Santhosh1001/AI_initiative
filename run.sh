#!/bin/bash

echo "===================================="
echo "Starting Offline RAG Chatbot..."
echo "===================================="
echo ""

# Activate virtual environment
source venv/bin/activate

# Check if Ollama is running
echo "Checking Ollama connection..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "WARNING: Cannot connect to Ollama"
    echo "Please ensure Ollama is running:"
    echo "  1. Open a new terminal"
    echo "  2. Run: ollama serve"
    echo ""
    echo "Attempting to continue anyway..."
    echo ""
fi

# Start the application
echo "Starting application..."
echo ""
python app.py
