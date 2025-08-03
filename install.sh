#!/bin/bash

# Marketing Analytics Dashboard - Quick Install Script
# This script provides a simple way to run the Python setup

set -e  # Exit on any error

echo "🚀 Marketing Analytics Dashboard - Quick Install"
echo "================================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

# Run the Python setup script
echo "Running automated setup..."
python3 setup.py "$@"