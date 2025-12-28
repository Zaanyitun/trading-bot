#!/bin/bash

echo "============================================================"
echo "Starting Trading Bot Web Dashboard"
echo "============================================================"
echo ""
echo "📊 The dashboard will start at:"
echo "   http://localhost:5000"
echo ""
echo "🔄 Auto-refreshes every 5 seconds"
echo "🛑 Press Ctrl+C to stop"
echo ""
echo "============================================================"
echo ""

cd "$(dirname "$0")"
python3 web_dashboard.py

