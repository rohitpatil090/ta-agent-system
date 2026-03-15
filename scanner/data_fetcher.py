"""
Market Data Fetcher
Fetches OHLCV data for all supported markets:
  - NSE/BSE Stocks (via yfinance)
  - Crypto (via ccxt → Binance)
  - Forex (via yfinance)
  - Commodities (via yfinance)
  - Indices (via yfinance)

Returns standardized dict format for all agents.
"""

import time
from datetime import datetime, timedelta
from typing import Optional

try:
    import yfinance as yf
except ImportError:
    yf = None

try:
    import ccxt
except ImportError:
    ccxt = None


# ------------------------------------------------------------------ #
#  Market Type → Symbol Mapping                                         #
# ------------------------------------------------------------------ #

MARKET_SUFFIX = {
    "NSE_STOCK": ".NS",
    "BSE_STOCK": ".BO",
    "FOREX": "",         # e.g. "EURUSD=X"
    "COMMODITY": "",     # e.g. "GC=F" for Gold
    "INDEX": "",         # e.g. "^NSEI" for Nifty50
    "CRYPTO": "",        # handled separately via ccxt
}

# Watchlists by market
WATCHLISTS = {
    "NSE_STOCK": [
        "RELIANCE", "HDFCBANK", "INFY", "TCS", "ICICIBANK",
        "SBIN", "BAJFINANCE", "ASIANPAINT", "MARUTI", "TITAN",
        "ADANIENT", "WIPRO", "AXISBANK", "LT", "SUNPHARMA",
        "NESTLEIND", "ULTRACEMCO", "HINDUNILVR", "POWERGRID", "NTPC",
    ],
    "BSE_STOCK": [
        "SENSEX",
    ],
    "CRYPTO": [
        "BTC/USDT", "ETH/USDT", "BNB/USDT", "SOL/USDT",
        "XRP/USDT", "ADA/USDT", "AVAX/USDT", "DOGE/USDT",
    ],
    "FOREX": [
        "EURUSD=X", "GBPUSD=X", "USDJPY=X", "USDCHF=X",
        "AUDUSD=X", "NZDUSD=X", "USDCAD=X", "USDINR=X",
    ],
    "COMMODITY": [
        "GC=F",    # Gold
        "SI=F",    # Silver
        "CL=F",    # Crude Oil
        "NG=F",    # Natural Gas
        "ZW=F",    # Wheat
    ],
    "INDEX": [
        "^NSEI",   # Nifty 50
        "^NSEBANK", # Nifty Bank
        "^BSESN",  # Sensex
        "^GSPC",   # S&P 500
        "^DJI",    # Dow Jones
        "^IXIC",   # Nasdaq
        "^FTSE",   # FTSE 100
        "^N225",   # Nikkei 225
    ],
}


def _rows_to_dicts(df) -> list[dict]:
    """Convert a pandas DataFrame to list of OHLCV dicts."""
    if df is None or len(df) == 0:
        return []
    records = []
    for idx, row in df.iterrows():
        records.append({
            "date": str(idx.date()),
            "open": float(row.get("Open", 0)),
            "high": float(row.get("High", 0)),
            "low": float(row.get("Low", 0)),
            "close": float(row.get("Close", 0)),
            "volume": float(row.get("Volume", 0)),
        })
    return records


class MarketDataFetcher:
    """Unified OHLCV fetcher for all market types."""

    def __init__(self):
        self._crypto_exchange = None
        if ccxt:
            self._crypto_exchange = ccxt.binance({"enableRateLimit": True})

    # ---------------------------------------------------------------- #
    #  Public Interface                                                  #
    # ---------------------------------------------------------------- #
    def fetch(self, symbol: str, market_type: str) -> dict:
        """
        Fetch monthly, weekly, and daily OHLCV data.

        Returns:
            {
                "monthly": [{"date":..., "open":..., ...}, ...],
                "weekly":  [...],
                "daily":   [...],
            }
        """
        if market_type == "CRYPTO":
            return self._fetch_crypto(symbol)
        else:
            return self._fetch_yfinance(symbol, market_type)

    def build_watchlist_dict(self, markets: list[str]) -> dict:
        """Build {symbol: market_type} dict for selected markets."""
        result = {}
        for market in markets:
            if market in WATCHLISTS:
                for symbol in WATCHLISTS[market]:
                    result[symbol] = market
        return result

    # ---------------------------------------------------------------- #
    #  YFinance Fetcher                                                  #
    # ---------------------------------------------------------------- #
    def _fetch_yfinance(self, symbol: str, market_type: str) -> dict:
        if yf is None:
            raise RuntimeError("yfinance not installed. Run: pip install yfinance")

        suffix = MARKET_SUFFIX.get(market_type, "")
        ticker_symbol = f"{symbol}{suffix}" if suffix and not symbol.endswith(suffix) else symbol

        ticker = yf.Ticker(ticker_symbol)

        # Monthly: 5 years back
        monthly_df = ticker.history(period="5y", interval="1mo")
        # Weekly: 2 years back
        weekly_df = ticker.history(period="2y", interval="1wk")
        # Daily: 1 year back
        daily_df = ticker.history(period="1y", interval="1d")

        return {
            "monthly": _rows_to_dicts(monthly_df),
            "weekly": _rows_to_dicts(weekly_df),
            "daily": _rows_to_dicts(daily_df),
        }

    # ---------------------------------------------------------------- #
    #  CCXT Crypto Fetcher                                               #
    # ---------------------------------------------------------------- #
    def _fetch_crypto(self, symbol: str) -> dict:
        if ccxt is None or self._crypto_exchange is None:
            raise RuntimeError("ccxt not installed. Run: pip install ccxt")

        def fetch_ohlcv(timeframe: str, limit: int) -> list[dict]:
            raw = self._crypto_exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            result = []
            for candle in raw:
                ts, o, h, l, c, v = candle
                result.append({
                    "date": datetime.utcfromtimestamp(ts / 1000).strftime("%Y-%m-%d"),
                    "open": o, "high": h, "low": l, "close": c, "volume": v,
                })
            return result

        return {
            "monthly": fetch_ohlcv("1M", 60),
            "weekly": fetch_ohlcv("1w", 104),
            "daily": fetch_ohlcv("1d", 365),
        }


# ------------------------------------------------------------------ #
#  Mock Data Provider (for testing without API keys)                   #
# ------------------------------------------------------------------ #
def mock_data_provider(symbol: str) -> dict:
    """
    Generates synthetic OHLCV data for testing.
    Creates a realistic uptrending market with proper structure.
    """
    import random
    random.seed(hash(symbol) % 1000)

    def gen_candles(n: int, start: float, volatility: float) -> list[dict]:
        candles = []
        price = start
        for i in range(n):
            direction = 1 if random.random() > 0.4 else -1
            change = price * volatility * random.random() * direction
            open_ = price
            close = price + change
            high = max(open_, close) + price * volatility * 0.3 * random.random()
            low = min(open_, close) - price * volatility * 0.3 * random.random()
            volume = random.randint(1_000_000, 10_000_000)
            date = (datetime.now() - timedelta(days=(n - i) * (30 if i < 60 else 7))).strftime("%Y-%m-%d")
            candles.append({
                "date": date,
                "open": round(open_, 2),
                "high": round(high, 2),
                "low": round(low, 2),
                "close": round(close, 2),
                "volume": volume,
            })
            price = close
        return candles

    base = random.uniform(100, 5000)
    return {
        "monthly": gen_candles(60, base, 0.05),
        "weekly": gen_candles(104, base, 0.03),
        "daily": gen_candles(365, base, 0.015),
    }
