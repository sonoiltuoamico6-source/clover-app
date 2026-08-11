#!/bin/bash
# Hardened Startup Script for Clover AI
echo "🚀 Launching Clover AI Enterprise..."
cd "$(dirname "$0")"

if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✅ Virtual Environment Active."
else
    echo "❌ Error: Virtual environment not found. Run the setup guide again."
    exit 1
fi

streamlit run app.py