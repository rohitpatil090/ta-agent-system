"""
models/data_models.py
─────────────────────
All Pydantic data models for the TA Agent System.
Price is fractal — the same models apply across all timeframes.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
from datetime import datetime
import pandas as pd
from pydantic import BaseModel, Field


# ─────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────

class MarketType(str, Enum):
    NSE       = "nse"
    CRYPTO    = "crypto"
    FOREX     = "forex"
    COMMODITY = "commodity"
    INDEX     = "index"

class Bias(str, Enum):
    BULLISH  = "BULLISH"
    BEARISH  = "BEARISH"
    NEUTRAL  = "NEUTRAL"
    RANGING  = "RANGING"

class SignalStrength(str, Enum):
    STRONG  = "STRONG"    # score >= 80
    MEDIUM  = "MEDIUM"    # score 60-79
    WEAK    = "WEAK"      # score 40-59
    NO_TRADE = "NO_TRADE" # score < 40

class Timeframe(str, Enum):
    MONTHLY = "1mo"
    WEEKLY  = "1wk"
    DAILY   = "1d"
    H4      = "4h"
    H1      = "1h"
    M15     = "15m"


# ─────────────────────────────────────────────
# Raw market data
# ─────────────────────────────────────────────

class OHLCV(BaseModel):
    timestamp: datetime
    open:   float
    high:   float
    low:    float
    close:  float
    volume: float

class SymbolData(BaseModel):
    symbol:      str
    market_type: MarketType
    timeframe:   Timeframe
    candles:     list[OHLCV]
    fetched_at:  datetime = Field(default_factory=datetime.utcnow)


# ─────────────────────────────────────────────
# Individual Agent Scores
# ─────────────────────────────────────────────

class AgentScore(BaseModel):
    agent_name:  str
    score:       float          # 0–100
    bias:        Bias
    signal:      SignalStrength
    key_levels:  list[float] = []
    notes:       str = ""
    sub_scores:  dict[str, float] = {}   # breakdown per criterion
    timeframe:   Timeframe = Timeframe.DAILY

class ChartSetupScore(AgentScore):
    agent_name: str = "ChartSetup"
    trend_clarity:    float = 0.0   # 0-20
    timeframe_align:  float = 0.0   # 0-20
    clean_candles:    float = 0.0   # 0-20
    volume_context:   float = 0.0   # 0-20
    overall_quality:  float = 0.0   # 0-20

class MarketStructureScore(AgentScore):
    agent_name: str = "MarketStructure"
    hh_hl_pattern:    float = 0.0
    lh_ll_pattern:    float = 0.0
    structure_break:  float = 0.0
    swing_clarity:    float = 0.0
    fractal_align:    float = 0.0   # fractal across TFs

class TrendScore(AgentScore):
    agent_name: str = "TrendAnalysis"
    ma_alignment:     float = 0.0
    trendline_intact: float = 0.0
    momentum:         float = 0.0
    trend_age:        float = 0.0
    pullback_quality: float = 0.0

class SupportResistanceScore(AgentScore):
    agent_name: str = "SupportResistance"
    fresh_level:      float = 0.0
    touch_count:      float = 0.0
    zone_width:       float = 0.0
    confluence:       float = 0.0
    distance_to_lvl:  float = 0.0

class DemandSupplyScore(AgentScore):
    agent_name: str = "DemandSupply"
    zone_strength:    float = 0.0
    base_quality:     float = 0.0
    origin_move:      float = 0.0
    zone_freshness:   float = 0.0
    institutional_sz: float = 0.0  # size of the zone

class CandlestickScore(AgentScore):
    agent_name: str = "Candlestick"
    pattern_quality:  float = 0.0
    pin_bar_score:    float = 0.0
    engulfing_score:  float = 0.0
    inside_bar_score: float = 0.0
    close_position:   float = 0.0  # where close sits in range

class BreakoutScore(AgentScore):
    agent_name: str = "Breakout"
    breakout_valid:   float = 0.0
    retest_quality:   float = 0.0
    volume_confirm:   float = 0.0
    false_break_risk: float = 0.0
    momentum_follow:  float = 0.0

class VolumeScore(AgentScore):
    agent_name: str = "Volume"
    breakout_vol:     float = 0.0
    dry_pullback:     float = 0.0
    climax_signal:    float = 0.0
    participation:    float = 0.0
    vol_trend:        float = 0.0

class ChartPatternScore(AgentScore):
    agent_name: str = "ChartPatterns"
    pattern_type:     str   = "none"
    pattern_quality:  float = 0.0
    context_fit:      float = 0.0
    target_projection: float = 0.0
    completion:       float = 0.0   # % complete

class MTFScore(AgentScore):
    agent_name: str = "MultiTimeframe"
    monthly_bias:    Bias = Bias.NEUTRAL
    weekly_bias:     Bias = Bias.NEUTRAL
    daily_bias:      Bias = Bias.NEUTRAL
    h4_bias:         Bias = Bias.NEUTRAL
    alignment_score: float = 0.0   # how aligned across TFs
    fractal_score:   float = 0.0   # self-similar structure

class TradePlanScore(AgentScore):
    agent_name: str = "TradePlanning"
    entry_quality:   float = 0.0
    sl_placement:    float = 0.0
    rr_ratio:        float = 0.0   # risk:reward
    target1:         float = 0.0
    target2:         float = 0.0
    max_risk_pct:    float = 1.0   # % of capital

class LiquidityScore(AgentScore):
    agent_name: str = "Liquidity"
    bsl_identified:  float = 0.0   # buy-side liquidity
    ssl_identified:  float = 0.0   # sell-side liquidity
    sweep_detected:  float = 0.0
    stop_hunt_risk:  float = 0.0
    smart_money_dir: Bias = Bias.NEUTRAL


# ─────────────────────────────────────────────
# Master Output
# ─────────────────────────────────────────────

class FinalSignal(BaseModel):
    symbol:          str
    market_type:     MarketType
    final_score:     float          # 0–100 weighted composite
    signal_strength: SignalStrength
    bias:            Bias
    entry_zone:      tuple[float, float] | None = None
    stop_loss:       float | None = None
    target_1:        float | None = None
    target_2:        float | None = None
    rr_ratio:        float | None = None
    agent_scores:    dict[str, AgentScore] = {}
    top_reason:      str = ""
    risk_factors:    list[str] = []
    scan_time:       datetime = Field(default_factory=datetime.utcnow)

    @property
    def is_tradeable(self) -> bool:
        return self.final_score >= 65 and self.signal_strength != SignalStrength.NO_TRADE


class ScanResult(BaseModel):
    scan_id:        str
    scan_time:      datetime = Field(default_factory=datetime.utcnow)
    market_type:    MarketType
    total_scanned:  int = 0
    signals:        list[FinalSignal] = []
    top_picks:      list[FinalSignal] = []   # top 5 per market

    def ranked(self) -> list[FinalSignal]:
        return sorted(self.signals, key=lambda x: x.final_score, reverse=True)
