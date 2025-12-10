#!/bin/bash
cd "$(dirname "$0")"

echo "Starting Resolume Layer Cleanup Tool..."

# Kill any existing process on port 8123
lsof -ti :8123 | xargs kill -9 2>/dev/null || true
echo

# Check for python3
if ! command -v python3 &> /dev/null; then
    echo "Python 3 not found! Please install Python 3.10+."
    exit 1
fi

echo "Checking dependencies..."
python3 -pip install -r requirements.txt

echo
echo "Launching Application..."
python3 -m resoclean.main

# Keep window open to see errors
echo "Process exited."
read -n 1 -s -r -p "Press any key to close..."
