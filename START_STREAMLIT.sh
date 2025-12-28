#!/bin/bash

echo "============================================================"
echo "Starting Streamlit Trading Bot Dashboard"
echo "============================================================"
echo ""

cd "$(dirname "$0")"

# Use python3 -m streamlit instead of streamlit command
echo "🚀 Starting Streamlit..."
echo ""
echo "The dashboard will open automatically in your browser"
echo "If it doesn't, go to: http://localhost:8501"
echo ""
echo "🛑 Press Ctrl+C to stop"
echo ""
echo "============================================================"
echo ""

python3 -m streamlit run streamlit_app.py
