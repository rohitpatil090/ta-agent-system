# TradingView Integration — Step-by-Step Guide

## Step 1: Deploy Your Scanner API
```bash
# Local testing
uvicorn scanner.main:app --reload --port 8000

# Public URL via ngrok
ngrok http 8000
# Or deploy to Railway/Render/Fly.io
```

## Step 2: Add Pine Script to TradingView
1. Open TradingView → Pine Script Editor
2. Paste contents of `tradingview/pine_scripts/01_master_alert_system.pine`
3. Click "Add to chart"
4. Set Webhook URL and Asset Type in script settings

## Step 3: Create Alerts
1. Click Alert button in TradingView
2. Condition: choose from Pine Script alert conditions:
   - `High Score Setup (>=70)` — Good setups
   - `Premium Setup (>=80)` — Best setups
   - `SSL Sweep + Bullish Trend` — Best long setup
   - `BSL Sweep + Bearish Trend` — Best short setup
3. Notifications → Webhook URL → paste your URL
4. Click Create

## Step 4: Batch Scan (programmatic)
```python
# Run scanner/batch_scan.py to scan all symbols at once
python -m scanner.batch_scan
```

## Step 5: View Dashboard
Open `dashboard/index.html` in browser.
Auto-refreshes every 30s from your running API.

## API Endpoints
- GET  /top/stocks         → top stock setups
- GET  /top/crypto         → top crypto setups
- GET  /top/all            → all markets, top 5 each
- POST /scan/single        → manual scan
- POST /webhook/tradingview → TradingView webhook receiver
- GET  /status             → system status

## Pro Tips
1. Daily timeframe gives clearest signal
2. Filter by Grade A+ for premium setups
3. Liquidity sweeps = highest probability
4. MTF score >= 8 = all timeframes aligned
5. Never trade a score below 50
