#!/bin/bash
#
# SWGOH Web Interface Launcher
# Quick launcher for the Flask web application
#

echo "=========================================="
echo "  SWGOH Data Analyzer - Web Interface"
echo "=========================================="
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    exit 1
fi

# Check if Flask is installed
if ! python3 -c "import flask" &> /dev/null; then
    echo "⚠️  Flask not found. Installing required packages..."
    pip3 install flask
fi

# Use port 5001 instead of 5000 (macOS AirPlay uses 5000)
export FLASK_PORT=5001

# Run the web server
python3 swgoh_web.py
