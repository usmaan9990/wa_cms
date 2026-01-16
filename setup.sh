#!/bin/bash

# ==========================================
# wa_cms - One-time Setup Script (EC2)
# ==========================================

set -e  # Exit on error

echo "=========================================="
echo "Setting up wa_cms on EC2..."
echo "=========================================="

# Get the directory where script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Working directory: $SCRIPT_DIR"

# Update system
echo ""
echo "1. Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install Python 3.10 (matching your local version)
echo ""
echo "2. Installing Python 3.10..."
sudo apt install software-properties-common -y
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install python3.10 python3.10-venv python3.10-dev python3-pip -y

# Verify Python version
python3.10 --version

# Install Node.js (for n8n)
echo ""
echo "3. Installing Node.js..."
curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install n8n globally
echo ""
echo "4. Installing n8n..."
sudo npm install -g n8n

# Install supervisor (process manager)
echo ""
echo "5. Installing supervisor..."
sudo apt install supervisor -y

# Create logs directory if not exists
echo ""
echo "6. Creating logs directory..."
mkdir -p "$SCRIPT_DIR/logs"

# Setup RAG environment
echo ""
echo "7. Setting up RAG Python environment..."
cd "$SCRIPT_DIR/rag"

# Create virtual environment with Python 3.10
python3.10 -m venv venv

# Activate and install dependencies
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Python version in venv:"
python --version

# Build ChromaDB
echo ""
echo "8. Building ChromaDB index..."
python rag.py --build

# Create .env from template
echo ""
echo "9. Creating .env file..."
cd "$SCRIPT_DIR"
if [ ! -f .env ]; then
    cp .env.example .env
    echo "⚠️  IMPORTANT: Edit .env and add your actual API keys!"
    echo "   Run: nano $SCRIPT_DIR/.env"
fi

# Create .n8n directory for fresh n8n instance
echo ""
echo "10. Creating n8n data directory..."
mkdir -p "$SCRIPT_DIR/.n8n"

echo ""
echo "=========================================="
echo "✅ Setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file: nano $SCRIPT_DIR/.env"
echo "2. Add your GROQ_API_KEY"
echo "3. Make start.sh executable: chmod +x $SCRIPT_DIR/start.sh"
echo "4. Run: $SCRIPT_DIR/start.sh"
echo ""
