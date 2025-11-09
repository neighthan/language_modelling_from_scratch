#!/bin/bash

# CS336 Interactive - Startup Script

echo "Starting CS336 Interactive..."
echo "========================================"
echo ""
echo "Server will be available at: http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""

# Activate uv environment and run the Flask app
uv run python -m backend.app
