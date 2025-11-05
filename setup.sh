#!/bin/bash

# Trading Bot Dashboard Setup Script

echo "=================================================="
echo "🤖 Trading Bot Dashboard Setup"
echo "=================================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version found"
echo ""

# Create virtual environment (optional but recommended)
echo "🔧 Do you want to create a virtual environment? (recommended)"
read -p "Create venv? (y/n): " create_venv

if [ "$create_venv" == "y" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
    echo ""
    echo "To activate the virtual environment, run:"
    echo "  source venv/bin/activate  (Mac/Linux)"
    echo "  venv\\Scripts\\activate    (Windows)"
    echo ""

    # Activate venv
    source venv/bin/activate 2>/dev/null || echo "Note: Activate venv manually before installing dependencies"
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Check for config.py
if [ ! -f "config.py" ]; then
    echo "⚠️  config.py not found!"
    echo ""
    echo "Please create config.py with your Binance API credentials:"
    echo ""
    echo "1. Copy the template:"
    echo "   cp config.py.template config.py"
    echo ""
    echo "2. Edit config.py and add your API keys:"
    echo "   api_key = 'your_key'"
    echo "   api_secret = 'your_secret'"
    echo ""
else
    echo "✓ config.py found"
    echo ""
fi

# Add to .gitignore if not present
if [ ! -f ".gitignore" ]; then
    echo "config.py" > .gitignore
    echo "venv/" >> .gitignore
    echo "__pycache__/" >> .gitignore
    echo "*.pyc" >> .gitignore
    echo "✓ Created .gitignore"
    echo ""
elif ! grep -q "config.py" .gitignore; then
    echo "config.py" >> .gitignore
    echo "✓ Added config.py to .gitignore"
    echo ""
fi

echo "=================================================="
echo "✅ Setup Complete!"
echo "=================================================="
echo ""
echo "📚 Next Steps:"
echo ""
echo "1. Configure your API keys in config.py"
echo "2. Review bot settings in bot.py"
echo "3. Start the bot with dashboard:"
echo "   python bot_with_dashboard.py"
echo ""
echo "4. Open dashboard in browser:"
echo "   http://localhost:5000"
echo ""
echo "📖 For detailed documentation, see:"
echo "   DASHBOARD_README.md"
echo ""
echo "⚠️  IMPORTANT: This bot trades with real money!"
echo "    Test with small amounts first."
echo ""
echo "=================================================="
