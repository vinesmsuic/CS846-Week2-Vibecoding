#!/bin/bash
# Navigate to the project directory
cd /Users/maxku/Desktop/W26/CS846/week2/CS846-Week2-Vibecoding

# Automatically clean up the port before starting the app
PORT=8000
if lsof -i :$PORT; then
  echo "Port $PORT is in use. Cleaning up..."
  lsof -ti :$PORT | xargs kill -9
fi

# Activate the uv environment
uv sync

# Start the FastAPI application
PYTHONPATH=/Users/maxku/Desktop/W26/CS846/week2/CS846-Week2-Vibecoding uvicorn app.__init__:app --reload --port $PORT