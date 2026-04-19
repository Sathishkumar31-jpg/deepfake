#!/usr/bin/env bash
# TruthLens AI - Deep Analysis Feature Setup Checklist

echo "=================================================="
echo "TruthLens AI Deep Analysis - Setup Checklist"
echo "=================================================="
echo ""

# Check Python
echo "✓ Checking Python installation..."
python --version || { echo "❌ Python not found"; exit 1; }
echo ""

# Install backend dependencies
echo "✓ Installing backend dependencies..."
cd backend
pip install -r requirements.txt || { echo "❌ Failed to install dependencies"; exit 1; }
echo "✅ Dependencies installed"
echo ""

# Check models can be imported
echo "✓ Verifying LLM modules..."
python -c "from models.llm_analyzer import LLMAnalyzer; print('✅ LLM Analyzer loaded')" || { 
    echo "❌ Failed to import LLM Analyzer"
    exit 1
}
echo ""

# Go back to root
cd ..

# Check frontend
echo "✓ Checking frontend..."
cd frontend
npm --version || { echo "⚠️  Node.js/npm not found (required for frontend)"; }
echo "✅ Frontend environment ready"
echo ""
cd ..

echo "=================================================="
echo "✅ Setup Complete! Follow these steps:"
echo "=================================================="
echo ""
echo "1️⃣  Start Backend (Terminal 1):"
echo "   cd backend && python main.py"
echo ""
echo "2️⃣  Start Frontend (Terminal 2):"
echo "   cd frontend && npm install && npm run dev"
echo ""
echo "3️⃣  Open Browser:"
echo "   http://localhost:5173"
echo ""
echo "4️⃣  Upload Content:"
echo "   Select Text/Image/Audio/Video and analyze"
echo ""
echo "5️⃣  View Results:"
echo "   See AI%, Real%, Fake% in bar charts and cards"
echo ""
echo "=================================================="
echo "📚 Documentation:"
echo "   • DEEP_ANALYSIS_GUIDE.md - Full guide"
echo "   • IMPLEMENTATION_SUMMARY.md - Quick summary"
echo "   • README.md - Project overview"
echo "=================================================="
echo ""
