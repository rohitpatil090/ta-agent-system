#!/bin/bash
# TA Agent System — Quick Start

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " TA AGENT SYSTEM — Starting up..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Install dependencies
echo "[1/3] Installing dependencies..."
pip install -r requirements.txt -q

# Create logs dir
mkdir -p logs

# Start API server
echo "[2/3] Starting API server on http://localhost:8000..."
echo "[3/3] Dashboard: http://localhost:8000/dashboard"
echo ""
echo "API Endpoints:"
echo "  GET  /scan/nse        — Scan NSE stocks"
echo "  GET  /scan/crypto     — Scan crypto"
echo "  GET  /analyze/SYMBOL  — Analyze single symbol"
echo "  POST /webhook/tradingview — TradingView alerts"
echo "  GET  /dashboard       — Visual terminal"
echo ""

python scanner/main.py
