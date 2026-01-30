#!/bin/bash

# GitHub Webhook Integration Application - Setup Script

echo "🚀 Setting up GitHub Webhook Integration Application..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "✓ Virtual environment created"

# Install dependencies
echo "📥 Installing dependencies..."
./venv/bin/pip install -r requirements.txt

echo "✓ Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please update .env with your MongoDB URI and other settings"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Update .env with your MongoDB URI: nano .env"
echo "2. Start MongoDB: mongod"
echo "3. Run the application: ./venv/bin/python run.py"
echo ""
echo "🌐 Application will be available at http://localhost:5000"
