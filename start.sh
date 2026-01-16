#!/bin/bash

# ==========================================
# wa_cms - Start Services
# ==========================================

# Get the directory where script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Load environment variables
if [ -f "$SCRIPT_DIR/.env" ]; then
    export $(cat "$SCRIPT_DIR/.env" | grep -v '^#' | xargs)
    echo "✅ Environment variables loaded from .env"
else
    echo "⚠️  Warning: .env file not found!"
fi

# Set n8n data folder
export N8N_USER_FOLDER="$SCRIPT_DIR"

echo "=========================================="
echo "Starting wa_cms Services..."
echo "=========================================="

# Start RAG API
echo "1. Starting RAG API on port 8001..."
cd "$SCRIPT_DIR/rag"
source venv/bin/activate
nohup uvicorn app:app --host 127.0.0.1 --port 8001 > "$SCRIPT_DIR/logs/rag_startup.log" 2>&1 &
RAG_PID=$!
echo "   RAG API started (PID: $RAG_PID)"

# Wait a bit
sleep 2

# Start n8n
echo "2. Starting n8n on port 5678..."
cd "$SCRIPT_DIR"
nohup n8n start > "$SCRIPT_DIR/logs/n8n_startup.log" 2>&1 &
N8N_PID=$!
echo "   n8n started (PID: $N8N_PID)"

# Save PIDs for later
echo "$RAG_PID" > "$SCRIPT_DIR/logs/rag.pid"
echo "$N8N_PID" > "$SCRIPT_DIR/logs/n8n.pid"

echo ""
echo "=========================================="
echo "✅ Services started!"
echo "=========================================="
echo ""
echo "Status:"
echo "  RAG API: http://localhost:8001"
echo "  RAG Docs: http://localhost:8001/docs"
echo "  n8n:     http://$(curl -s ifconfig.me):5678"
echo ""
echo "Check logs:"
echo "  RAG:  tail -f $SCRIPT_DIR/logs/rag.log"
echo "  n8n:  tail -f $SCRIPT_DIR/logs/n8n_startup.log"
echo ""
echo "Stop services:"
echo "  $SCRIPT_DIR/stop.sh"
echo ""
