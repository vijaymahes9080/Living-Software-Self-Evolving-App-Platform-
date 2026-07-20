#!/bin/bash
# Living Software App Platform Startup Script for Linux/macOS.

# Exit immediately if a command exits with a non-zero status
set -e

# Resolve directory
WORKSPACE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "Workspace root resolved to: $WORKSPACE_ROOT"

# 1. Verify Virtualenv
PYTHON_BIN="$WORKSPACE_ROOT/backend/venv/bin/python"
if [ ! -f "$PYTHON_BIN" ]; then
    echo "Warning: backend virtual environment not found. Trying default python..."
    PYTHON_BIN="python"
fi

# 2. Database Initialization
echo "Running Database Migrations/Seeds..."
$PYTHON_BIN "$WORKSPACE_ROOT/backend/app/db/init_db.py"

# 3. Launch Backend API (Uvicorn)
echo "Starting FastAPI Engine API on port 3001..."
$PYTHON_BIN -m uvicorn backend.app.main:app --host 0.0.0.0 --port 3001 --reload &
BACKEND_PID=$!

# 4. Launch Next.js Frontend Dev Server
echo "Starting Next.js Frontend Dashboard on port 3000..."
cd "$WORKSPACE_ROOT/frontend"
npm run dev &
FRONTEND_PID=$!

# 5. Launch Telemetry Simulator
echo "Waiting 5 seconds for backend server to initialize..."
sleep 5

echo "Starting Telemetry Event Mock Generator..."
cd "$WORKSPACE_ROOT"
$PYTHON_BIN scripts/simulate_telemetry.py &
TELEMETRY_PID=$!

echo "--------------------------------------------------------"
echo "Living Software Platform Started successfully!"
echo "Dashboard Console: http://localhost:3000"
echo "FastAPI Engine API: http://localhost:3001/docs"
echo "Press Ctrl+C to terminate all services..."
echo "--------------------------------------------------------"

# Handle shutdown
cleanup() {
    echo "Shutting down platform processes..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    kill $TELEMETRY_PID 2>/dev/null || true
    exit 0
}

trap cleanup INT TERM

# Keep script alive
while true; do
    sleep 1
done
