"""
Base Agent — All 12 TA agents inherit from this.
Provides: data access, indicator helpers, scoring, output formatting.
"""
import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class AgentResult:
    agent: str
    symbol: str
    score: float
    direction: str       # bullish | bearish | neutral
    conviction: str      # high | medium | low
    details: dict
    notes: str


class BaseAgent(ABC):
    name: str = "base"
    weight: float = 0.0

    def __init__(self):
        self.logger = logging.getLogger(f"agent.{self.name}")

    @abstractmethod
    def analyze(self, symbol: str, data: dict) -> AgentResult:
        """Run analysis. data = {'daily': df, 'weekly': df, 'monthly': df, ...}"""
        pass

    # ─── Indicator Helpers ───────────────────────────────────────────────────

    def ema(self, series: pd.Series, period: int) -> pd.Series:
        return series.ewm(span=period, adjust=False).mean()

    def sma(self, series: pd.Series, period: int) -> pd.Series:
        return series.rolling(period).mean()

    def atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        hl = df["high"] - df["low"]
        hc = (df["high"] - df["close"].shift()).abs()
        lc = (df["low"] - df["close"].shift()).abs()
        tr = pd.concat([hl, hc, lc], axis=1).max(axis=1)
        return tr.rolling(period).mean()

    def rsi(self, series: pd.Series, period: int = 14) -> pd.Series:
        delta = series.diff()
        gain = delta.where(delta > 0, 0).rolling(period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
        rs = gain / loss.replace(0, np.nan)
        return 100 - (100 / (1 + rs))

    def adx(self, df: pd.DataFrame, period: int = 14) -> dict:
        """Returns ADX, DI+, DI-"""
        high, low, close = df["high"], df["low"], df["close"]
        tr = self.atr(df, period)
        dm_plus = (high.diff()).where((high.diff() > low.diff().abs()) & (high.diff() > 0), 0)
        dm_minus = (low.diff().abs()).where((low.diff().abs() > high.diff()) & (low.diff() < 0), 0)
        di_plus = 100 * dm_plus.rolling(period).mean() / tr.replace(0, np.nan)
        di_minus = 100 * dm_minus.rolling(period).mean() / tr.replace(0, np.nan)
        dx = 100 * (di_plus - di_minus).abs() / (di_plus + di_minus).replace(0, np.nan)
        adx_val = dx.rolling(period).mean()
        return {
            "adx": float(adx_val.iloc[-1]) if not adx_val.empty else 0,
            "di_plus": float(di_plus.iloc[-1]) if not di_plus.empty else 0,
            "di_minus": float(di_minus.iloc[-1]) if not di_minus.empty else 0
        }

    def obv(self, df: pd.DataFrame) -> pd.Series:
        direction = np.where(df["close"] > df["close"].shift(), 1, -1)
        return (df["volume"] * direction).cumsum()

    def swing_highs(self, df: pd.DataFrame, lookback: int = 5) -> pd.Series:
        return df["high"][(df["high"] == df["high"].rolling(lookback * 2 + 1, center=True).max())]

    def swing_lows(self, df: pd.DataFrame, lookback: int = 5) -> pd.Series:
        return df["low"][(df["low"] == df["low"].rolling(lookback * 2 + 1, center=True).min())]

    def vol_avg(self, df: pd.DataFrame, period: int = 20) -> float:
        return float(df["volume"].rolling(period).mean().iloc[-1])

    def score_to_conviction(self, score: float) -> str:
        if score >= 80: return "high"
        if score >= 65: return "medium"
        return "low"

    def safe_df(self, data: dict, tf: str, min_bars: int = 20) -> Optional[pd.DataFrame]:
        df = data.get(tf)
        if df is None or len(df) < min_bars:
            return None
        return df
