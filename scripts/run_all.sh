#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

if [ ! -f ".env" ]; then
  echo "ERROR: .env file not found. Copy .env.example and add your ANTHROPIC_API_KEY."
  exit 1
fi

source .env 2>/dev/null || true
FASTAPI_PORT="${FASTAPI_PORT:-8000}"
STREAMLIT_PORT="${STREAMLIT_PORT:-8501}"

echo "Starting FastAPI backend on port $FASTAPI_PORT..."
uvicorn api.main:app --host 0.0.0.0 --port "$FASTAPI_PORT" &
FASTAPI_PID=$!

echo "Waiting for FastAPI to be ready..."
for i in $(seq 1 20); do
  if curl -sf "http://localhost:$FASTAPI_PORT/health" > /dev/null 2>&1; then
    echo "FastAPI is ready."
    break
  fi
  sleep 1
done

echo "Starting Streamlit UI on port $STREAMLIT_PORT..."
streamlit run ui/app.py --server.port "$STREAMLIT_PORT" --server.address 0.0.0.0

# Cleanup on exit
kill $FASTAPI_PID 2>/dev/null || true
