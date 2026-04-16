#!/bin/bash
# ─── PropWise AI – Startup Script ───────────────────────────────────────────

echo ""
echo "🏠 ======================================"
echo "   PropWise AI Property Advisor"
echo "   Starting all services..."
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt -q

# Set API Key if provided as argument
if [ ! -z "$1" ]; then
    export GEMINI_API_KEY="$1"
    echo "✅ Gemini API Key set from argument"
else
    if [ -f .env ]; then
        export $(cat .env | xargs)
        echo "✅ Loaded environment from .env file"
    else
        echo "⚠️  No API Key provided. Set GEMINI_API_KEY in .env or pass as argument: ./start.sh YOUR_KEY"
    fi
fi

echo ""
echo "🚀 Starting FastAPI backend on http://localhost:8000 ..."
cd backend
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
cd ..

echo "⏳ Waiting for backend to start..."
sleep 3

echo "🎨 Starting Streamlit frontend on http://localhost:8501 ..."
cd frontend
streamlit run app.py --server.port 8501 --server.address 0.0.0.0 &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ ======================================"
echo "   PropWise AI is running!"
echo ""
echo "   🌐 Frontend:  http://localhost:8501"
echo "   ⚡ API Docs:  http://localhost:8000/docs"
echo "   📊 API Root:  http://localhost:8000"
echo ""
echo "   Press Ctrl+C to stop all services"
echo "========================================"
echo ""

# Trap Ctrl+C to kill both processes
trap "echo '🛑 Shutting down...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM

wait
