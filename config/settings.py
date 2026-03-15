"""
System Configuration
"""

# ── API Settings ──────────────────────────────────────────────────────
ANTHROPIC_MODEL   = "claude-sonnet-4-20250514"
MAX_TOKENS        = 2048
MAX_WORKERS       = 4          # Parallel agent threads

# ── Scoring Thresholds ────────────────────────────────────────────────
MIN_COMPOSITE_TO_TRADE  = 60   # Out of 110
MIN_SEQUENTIAL_GATE     = 30   # Gate after Stage 1
MIN_STARS_FOR_ALERT     = 3    # Minimum stars to report

# ── Trade Risk Settings ───────────────────────────────────────────────
DEFAULT_RISK_PCT        = 1.0  # % of account per trade
MAX_TOTAL_RISK_PCT      = 6.0  # Max all open trades combined
ATR_STOP_MULTIPLIER     = 1.0  # Stop = entry ± N * ATR

# ── Timeframes ────────────────────────────────────────────────────────
TIMEFRAMES = {
    "monthly": {"label": "Monthly",  "yf_period": "5y",  "yf_interval": "1mo",  "candles": 60},
    "weekly":  {"label": "Weekly",   "yf_period": "2y",  "yf_interval": "1wk",  "candles": 104},
    "daily":   {"label": "Daily",    "yf_period": "1y",  "yf_interval": "1d",   "candles": 252},
}

# ── Market Type Configs ───────────────────────────────────────────────
MARKET_CONFIGS = {
    "NSE_STOCK": {
        "suffix": ".NS",
        "currency": "INR",
        "trading_hours": "09:15-15:30 IST",
        "lot_size": 1,
        "index_benchmark": "^NSEI",
    },
    "BSE_STOCK": {
        "suffix": ".BO",
        "currency": "INR",
        "trading_hours": "09:15-15:30 IST",
        "lot_size": 1,
        "index_benchmark": "^BSESN",
    },
    "CRYPTO": {
        "suffix": "",
        "currency": "USDT",
        "trading_hours": "24/7",
        "lot_size": 0.001,
        "index_benchmark": "BTC/USDT",
        "exchange": "binance",
    },
    "FOREX": {
        "suffix": "=X",
        "currency": "USD",
        "trading_hours": "Mon-Fri 00:00-24:00 UTC",
        "lot_size": 1000,
        "index_benchmark": "DXY",
    },
    "COMMODITY": {
        "suffix": "=F",
        "currency": "USD",
        "trading_hours": "Various",
        "lot_size": 1,
        "index_benchmark": "^BCOM",
    },
    "INDEX": {
        "suffix": "",
        "currency": "Local",
        "trading_hours": "Local Exchange",
        "lot_size": 1,
        "index_benchmark": "^GSPC",
    },
}
