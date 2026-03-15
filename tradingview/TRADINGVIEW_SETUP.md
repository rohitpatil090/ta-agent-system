# Connecting TA Agent System to TradingView

## Step 1 — Add Pine Scripts to TradingView

Go to TradingView → Pine Script Editor → Paste each script:

| File | Purpose |
|---|---|
| `01_structure_liquidity.pine` | Market structure + liquidity sweep alerts |
| `02_demand_supply_zones.pine` | Demand/supply zone detection and alerts |
| `03_mtf_alignment_scanner.pine` | Multi-timeframe alignment table + alerts |
| `04_volume_breakout.pine` | Volume-confirmed breakout + dry retest alerts |

**Add all 4 to your charts. Each one watches a different agent's signals.**

---

## Step 2 — Set Up Webhook Alerts

For each alert condition in the Pine scripts:

1. Right-click any alert condition → **Create Alert**
2. In the alert settings:
   - **Condition**: Select the alertcondition name (e.g., "SSL Sweep in Uptrend")
   - **Webhook URL**: `http://YOUR_SERVER_IP:8000/webhook/tradingview`
   - **Message**: Leave as-is (the JSON is already in the Pine script)
3. Click **Create**

---

## Step 3 — Run the Backend

```bash
cd ta-agent-system
pip install -r requirements.txt
python scanner/main.py
```

The API runs on `http://localhost:8000`
- Webhook endpoint: `POST /webhook/tradingview`
- Manual scan: `GET /scan/nse`
- Single symbol: `GET /analyze/RELIANCE.NS`
- Dashboard: `GET /dashboard`

---

## Step 4 — Expose to the Internet (for TradingView webhooks)

TradingView requires a **public HTTPS URL** for webhooks.

**Option A: ngrok (easiest)**
```bash
ngrok http 8000
# Use the HTTPS URL: https://xxxx.ngrok.io/webhook/tradingview
```

**Option B: Deploy to a VPS**
```bash
# On any Ubuntu VPS:
git clone your-repo
cd ta-agent-system
pip install -r requirements.txt
# Use Nginx reverse proxy + SSL (Let's Encrypt)
```

---

## Step 5 — Which Symbols to Watch

### For NSE Stocks
Add the MTF alignment script to Nifty 50 stocks on **Daily chart**.
When the alert fires → webhook calls our API → full 12-agent analysis runs.

### For Crypto  
Add all 4 scripts to major pairs on **4H and Daily charts**.
Crypto moves faster — 4H alerts are important.

### For Forex
Use **Daily and 4H** for major pairs.
Recommended: EURUSD, GBPUSD, USDJPY, USDINR (for Indian traders).

---

## Step 6 — Alert Cascade Architecture

```
TradingView (Pine Script)
  → Detects signal (MTF aligned, liquidity sweep, volume breakout)
  → Fires webhook to /webhook/tradingview
  
FastAPI Backend
  → Receives alert
  → Fetches fresh OHLCV data for that symbol
  → Runs all 12 agents (parallel + sequential + hierarchical)
  → Computes master score
  
If score ≥ 65:
  → Logs the trade setup
  → (Optional) Send Telegram / Email notification
  → Adds to dashboard top picks

Dashboard
  → Shows top picks by market category
  → Click any symbol for full agent breakdown + trade plan
```

---

## Notifications (Optional: Telegram)

Add to your `.env`:
```
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

The system will auto-notify when a symbol scores ≥ 80 (high conviction).

---

## Key Settings

Edit `config/settings.yaml`:
```yaml
min_qualifying_score: 65   # Only these appear in top picks
top_picks_count: 5          # How many per market
fractal.min_aligned_timeframes: 2  # Minimum TF alignment required
```
