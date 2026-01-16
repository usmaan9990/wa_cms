#!/bin/bash

# ==========================================
# wa_cms - Stop Services
# ==========================================

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "Stopping wa_cms services..."

# Stop using saved PIDs if available
if [ -f "$SCRIPT_DIR/logs/rag.pid" ]; then
    RAG_PID=$(cat "$SCRIPT_DIR/logs/rag.pid")
    kill $RAG_PID 2>/dev/null && echo "✅ RAG API stopped (PID: $RAG_PID)"
    rm "$SCRIPT_DIR/logs/rag.pid"
fi

if [ -f "$SCRIPT_DIR/logs/n8n.pid" ]; then
    N8N_PID=$(cat "$SCRIPT_DIR/logs/n8n.pid")
    kill $N8N_PID 2>/dev/null && echo "✅ n8n stopped (PID: $N8N_PID)"
    rm "$SCRIPT_DIR/logs/n8n.pid"
fi

# Fallback: kill by process name
pkill -f "uvicorn app:app" && echo "✅ RAG API stopped (by name)"
pkill -f "n8n start" && echo "✅ n8n stopped (by name)"

echo ""
echo "All services stopped."
