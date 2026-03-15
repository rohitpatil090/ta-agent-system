"""Market Router — classifies symbols and prepares data for agents."""
from scanner.models import WebhookPayload, ScanRequest


CRYPTO_KEYWORDS = ["USDT", "USDC", "BTC", "ETH", "BNB", "SOL", "PERP"]
FOREX_KEYWORDS = ["USD", "EUR", "GBP", "JPY", "AUD", "CHF", "CAD", "INR", "NZD"]
COMMODITY_KEYWORDS = ["GOLD", "SILVER", "CRUDE", "OIL", "NATURALGAS", "COPPER", "WHEAT"]
INDEX_KEYWORDS = ["NIFTY", "SENSEX", "SPX", "NDX", "DJI", "BANKNIFTY", "VIX", "FTSE"]
NSE_EXCHANGES = ["NSE", "BSE"]


class MarketRouter:
    """Route symbols to correct asset type."""

    def classify(self, symbol: str, exchange: str = "") -> str:
        sym = symbol.upper()
        exc = exchange.upper() if exchange else ""
        
        if any(k in sym for k in CRYPTO_KEYWORDS):
            return "crypto"
        if any(k in sym for k in INDEX_KEYWORDS):
            return "indices"
        if any(k in sym for k in COMMODITY_KEYWORDS):
            return "commodities"
        if exc in NSE_EXCHANGES:
            return "stocks"
        # Check if it's a forex pair (6 chars, known currencies)
        if len(sym) == 6:
            if any(sym.startswith(k) or sym.endswith(k) for k in ["USD","EUR","GBP","JPY","AUD"]):
                return "forex"
        return "stocks"  # default

    def prepare_market_data(self, payload: WebhookPayload) -> dict:
        asset_type = payload.asset_type or self.classify(payload.symbol, payload.exchange or "")
        return {
            "symbol": payload.symbol,
            "asset_type": asset_type,
            "exchange": payload.exchange,
            "current_price": payload.close,
            "ohlcv": {
                "latest": {
                    "open": payload.open,
                    "high": payload.high,
                    "low": payload.low,
                    "close": payload.close,
                    "volume": payload.volume,
                    "time": payload.time
                }
            },
            "recent_candles": [],
            "key_levels": [],
            "indicators": {},
            "emas": {},
            "volume_data": {},
            "tf_summaries": {},
        }

    def prepare_from_request(self, req: ScanRequest) -> dict:
        return {
            "symbol": req.symbol,
            "asset_type": req.asset_type,
            "exchange": req.exchange,
            "current_price": req.current_price,
            "ohlcv": {},
            "recent_candles": [],
            "key_levels": [],
            "indicators": {},
            "emas": {},
            "volume_data": {},
            "tf_summaries": {},
        }
