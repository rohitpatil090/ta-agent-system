"""
TA Agent System — FastAPI Scanner Backend
Runs the full multi-agent pipeline and serves results via REST API.
TradingView webhooks are received here.
"""
import asyncio
import logging
import os
import sys
import json
from datetime import datetime
from typing import Optional, List

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import yaml
import hmac
import hashlib

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from scanner.data_feed import get_multi_timeframe_data, load_watchlist
from orchestrator.master import MasterOrchestrator

# ─── Setup ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s"
)
logger = logging.getLogger("ta_system")

with open(os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "markets.yaml")) as f:
    markets_config = yaml.safe_load(f)

app = FastAPI(
    title="TA Agent System",
    description="12-agent technical analysis scanner for stocks, crypto, forex, commodities & indices",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = MasterOrchestrator(markets_config)

# In-memory result cache
scan_cache = {}
last_scan_time = {}


# ─── Models ─────────────────────────────────────────────────────────────────
class ScanRequest(BaseModel):
    market: str  # nse|crypto|forex|commodities|indices
    symbols: Optional[List[str]] = None
    top_n: Optional[int] = 5
    min_score: Optional[float] = 65.0

class TVAlert(BaseModel):
    symbol: str
    market: str
    signal: str
    timeframe: str
    price: float
    volume: Optional[float] = None
    extra: Optional[dict] = None


# ─── Routes ─────────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return {
        "system": "TA Agent System v1.0",
        "markets": ["nse", "bse", "crypto", "forex", "commodities", "indices"],
        "agents": 12,
        "status": "online",
        "dashboard": "/dashboard"
    }

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Serve the HTML dashboard"""
    dashboard_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dashboard", "index.html")
    if os.path.exists(dashboard_path):
        with open(dashboard_path) as f:
            return HTMLResponse(f.read())
    return HTMLResponse("<h1>Dashboard not found. Run build first.</h1>")

@app.post("/scan")
async def scan(req: ScanRequest, background_tasks: BackgroundTasks):
    """Run a full market scan"""
    market = req.market.lower()
    symbols = req.symbols

    if symbols is None:
        symbols = load_watchlist(market)
        if not symbols:
            raise HTTPException(400, f"No symbols found for market: {market}")

    # Check cache
    cache_key = f"{market}_{','.join(symbols[:5])}"
    if cache_key in scan_cache:
        age = (datetime.utcnow() - last_scan_time[cache_key]).seconds
        if age < 300:
            return {"cached": True, "age_seconds": age, "results": scan_cache[cache_key]}

    # Run scan
    results = []
    for symbol in symbols[:req.top_n * 3]:  # Scan 3x top_n, return best
        try:
            mtype = "crypto" if "/" in symbol else market
            data = await get_multi_timeframe_data(symbol, mtype)
            result = await orchestrator.analyze_symbol(symbol, market, data)
            if result and result.master_score >= req.min_score:
                results.append({
                    "symbol": result.symbol,
                    "market": result.market,
                    "score": result.master_score,
                    "direction": result.direction,
                    "conviction": result.conviction,
                    "agent_scores": result.agent_scores,
                    "trade_plan": result.trade_plan,
                    "timestamp": result.timestamp
                })
        except Exception as e:
            logger.error(f"Scan error {symbol}: {e}")

    results.sort(key=lambda x: x["score"], reverse=True)
    top = results[:req.top_n]

    scan_cache[cache_key] = top
    last_scan_time[cache_key] = datetime.utcnow()

    return {"cached": False, "market": market, "count": len(top), "results": top}


@app.get("/scan/{market}")
async def quick_scan(market: str, top_n: int = 5):
    """Quick GET scan for a market"""
    symbols = load_watchlist(market)
    if not symbols:
        raise HTTPException(404, f"Market not found: {market}")
    req = ScanRequest(market=market, symbols=symbols, top_n=top_n)
    return await scan(req, BackgroundTasks())


@app.get("/analyze/{symbol}")
async def analyze_symbol(symbol: str, market: str = "nse"):
    """Analyze a single symbol"""
    mtype = "crypto" if "/" in symbol else market
    data = await get_multi_timeframe_data(symbol, mtype)
    if not data:
        raise HTTPException(404, f"No data for {symbol}")
    result = await orchestrator.analyze_symbol(symbol, market, data)
    if not result:
        return {"symbol": symbol, "score": 0, "message": "Below minimum score threshold"}
    return {
        "symbol": result.symbol,
        "score": result.master_score,
        "direction": result.direction,
        "conviction": result.conviction,
        "agents": result.agent_scores,
        "trade_plan": result.trade_plan
    }


@app.post("/webhook/tradingview")
async def tradingview_webhook(request: Request, background_tasks: BackgroundTasks):
    """Receive TradingView alerts via webhook"""
    body = await request.body()
    try:
        alert = json.loads(body)
    except:
        raise HTTPException(400, "Invalid JSON")

    symbol = alert.get("symbol", "").replace(":", "/")
    market = alert.get("market", "nse")

    logger.info(f"TV Alert received: {symbol} | {alert.get('signal')} | {alert.get('timeframe')}")

    # Trigger analysis in background
    background_tasks.add_task(
        _process_tv_alert, symbol, market, alert
    )

    return {"status": "received", "symbol": symbol}


async def _process_tv_alert(symbol: str, market: str, alert: dict):
    """Process a TradingView alert asynchronously"""
    try:
        mtype = "crypto" if "/" in symbol else market
        data = await get_multi_timeframe_data(symbol, mtype)
        result = await orchestrator.analyze_symbol(symbol, market, data)
        if result:
            logger.info(f"TV Alert Analysis: {symbol} → Score={result.master_score}, Dir={result.direction}")
            # In production: send to notification system (Telegram, email, etc.)
    except Exception as e:
        logger.error(f"TV alert processing error: {e}")


@app.get("/markets")
async def list_markets():
    """List all available markets and their symbols"""
    result = {}
    for market in ["nse", "crypto", "forex", "commodities", "indices"]:
        result[market] = load_watchlist(market)
    return result


@app.get("/health")
async def health():
    return {"status": "healthy", "agents": len(orchestrator.agents), "timestamp": datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
