"""
Data Feed Module
Fetches OHLCV data from yfinance (stocks/forex/commodities/indices) and ccxt (crypto)
"""
import asyncio
import pandas as pd
import numpy as np
import yfinance as yf
import ccxt.async_support as ccxt
from typing import Optional
import yaml, os, logging

logger = logging.getLogger(__name__)

TF_MAP = {
    "monthly": "1mo", "weekly": "1wk", "daily": "1d",
    "4h": "1h",  # yfinance: nearest 1h; use 4h for ccxt
    "1h": "1h", "15m": "15m"
}

CCXT_TF_MAP = {
    "monthly": "1M", "weekly": "1w", "daily": "1d",
    "4h": "4h", "1h": "1h", "15m": "15m"
}


async def fetch_ohlcv_yfinance(symbol: str, timeframe: str = "daily", bars: int = 200) -> Optional[pd.DataFrame]:
    """Fetch OHLCV from yfinance (stocks, forex, indices, commodities)"""
    try:
        interval = TF_MAP.get(timeframe, "1d")
        period_map = {
            "1mo": "5y", "1wk": "2y", "1d": "1y",
            "1h": "60d", "15m": "30d"
        }
        period = period_map.get(interval, "1y")
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        if df.empty:
            return None
        df = df.rename(columns={
            "Open": "open", "High": "high", "Low": "low",
            "Close": "close", "Volume": "volume"
        })
        return df[["open", "high", "low", "close", "volume"]].tail(bars)
    except Exception as e:
        logger.error(f"yfinance error for {symbol}: {e}")
        return None


async def fetch_ohlcv_ccxt(symbol: str, timeframe: str = "daily", bars: int = 200) -> Optional[pd.DataFrame]:
    """Fetch OHLCV from Binance via ccxt (crypto)"""
    exchange = ccxt.binance()
    try:
        tf = CCXT_TF_MAP.get(timeframe, "1d")
        ohlcv = await exchange.fetch_ohlcv(symbol, tf, limit=bars)
        df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        df.set_index("timestamp", inplace=True)
        return df
    except Exception as e:
        logger.error(f"ccxt error for {symbol}: {e}")
        return None
    finally:
        await exchange.close()


async def get_multi_timeframe_data(symbol: str, market_type: str) -> dict:
    """Fetch data for all timeframes for a given symbol"""
    timeframes = ["monthly", "weekly", "daily", "4h", "1h"]
    result = {}
    for tf in timeframes:
        if market_type == "crypto":
            df = await fetch_ohlcv_ccxt(symbol, tf)
        else:
            df = await fetch_ohlcv_yfinance(symbol, tf)
        if df is not None and len(df) >= 20:
            result[tf] = df
    return result


def load_watchlist(market_type: str, base_dir: str = None) -> list:
    """Load symbols from watchlist file"""
    if base_dir is None:
        base_dir = os.path.join(os.path.dirname(__file__), "watchlists")
    file_map = {
        "nse": "nse_stocks.txt", "bse": "bse_stocks.txt",
        "crypto": "crypto.txt", "forex": "forex.txt",
        "commodities": "commodities.txt", "indices": "indices.txt"
    }
    fname = file_map.get(market_type, f"{market_type}.txt")
    fpath = os.path.join(base_dir, fname)
    if not os.path.exists(fpath):
        logger.warning(f"Watchlist not found: {fpath}")
        return []
    with open(fpath) as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]
