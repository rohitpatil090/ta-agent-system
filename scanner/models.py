"""Pydantic models for API requests/responses."""
from pydantic import BaseModel
from typing import Optional, Dict, Any, List


class WebhookPayload(BaseModel):
    """TradingView webhook payload format."""
    symbol: str
    exchange: Optional[str] = None
    interval: Optional[str] = "D"
    close: Optional[float] = None
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    volume: Optional[float] = None
    time: Optional[str] = None
    # Custom fields from Pine Script
    alert_type: Optional[str] = None
    asset_type: Optional[str] = None  # stocks|crypto|forex|commodities|indices
    extra: Optional[Dict[str, Any]] = None


class ScanRequest(BaseModel):
    """Manual scan request."""
    symbol: str
    asset_type: str  # stocks|crypto|forex|commodities|indices
    exchange: Optional[str] = None
    current_price: Optional[float] = None
    include_ohlcv: Optional[bool] = True


class ScanResult(BaseModel):
    """Final orchestrator output."""
    symbol: str
    asset_type: str
    final_score: float
    grade: str
    final_bias: str
    agent_scores: Dict[str, float]
    top_signals: List[str]
    watchlist_worthy: bool
    timestamp: str
