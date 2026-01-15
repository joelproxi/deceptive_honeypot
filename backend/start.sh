#!/bin/bash

# Activate virtual environment and run the backend
cd "$(dirname "$0")"

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  Creating .env file..."
    cp .env.example .env
    echo "✅ .env created. Please edit it with your OPENAI_API_KEY"
fi

# Run with uv
echo "🚀 Starting Deceptive Digital Twin Backend..."
uv run python main.py
