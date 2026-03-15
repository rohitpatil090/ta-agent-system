"""Trend Analysis Agent — EMA cascade, ADX, trendline direction"""
from .base_agent import BaseAgent, AgentResult
import numpy as np


class TrendAgent(BaseAgent):
    name = "trend_analysis"
    weight = 0.10

    def analyze(self, symbol: str, data: dict) -> AgentResult:
        results = {}
        for tf in ["monthly", "weekly", "daily"]:
            df = self.safe_df(data, tf)
            if df is None:
                continue
            results[tf] = self._analyze_trend(df)

        if not results:
            return AgentResult(self.name, symbol, 0, "neutral", "low", {}, "No data")

        # Weight: monthly 40, weekly 35, daily 25
        weights = {"monthly": 0.4, "weekly": 0.35, "daily": 0.25}
        score = sum(results[tf]["score"] * weights[tf] for tf in results if tf in weights)

        directions = [results[tf]["direction"] for tf in results]
        direction = max(set(directions), key=directions.count)

        daily = results.get("daily", {})
        return AgentResult(
            agent=self.name, symbol=symbol,
            score=round(min(100, score), 1),
            direction=direction,
            conviction=self.score_to_conviction(score),
            details={
                "monthly_trend": results.get("monthly", {}).get("direction"),
                "weekly_trend": results.get("weekly", {}).get("direction"),
                "daily_trend": daily.get("direction"),
                "adx": daily.get("adx", 0),
                "ema_cascade": daily.get("ema_cascade"),
            },
            notes=f"ADX={daily.get('adx',0):.1f}, EMA={daily.get('ema_cascade')}"
        )

    def _analyze_trend(self, df) -> dict:
        close = df["close"]
        ema20 = self.ema(close, 20).iloc[-1]
        ema50 = self.ema(close, 50).iloc[-1]
        ema200 = self.ema(close, 200).iloc[-1] if len(df) >= 200 else None
        current = close.iloc[-1]
        adx_data = self.adx(df)
        adx_val = adx_data["adx"]

        # EMA cascade
        if ema200:
            if ema20 > ema50 > ema200:
                ema_cascade = "bullish"
                ema_score = 25
            elif ema20 < ema50 < ema200:
                ema_cascade = "bearish"
                ema_score = 25
            else:
                ema_cascade = "tangled"
                ema_score = 5
        else:
            ema_cascade = "bullish" if ema20 > ema50 else "bearish"
            ema_score = 15

        # Price vs EMA200
        price_score = 15 if (ema200 and current > ema200) else (0 if ema200 else 5)

        # ADX
        adx_score = min(30, adx_val) if adx_val > 20 else 5
        trending = adx_val > 25

        # Direction
        direction_score = 0
        if ema_cascade == "bullish" and adx_data["di_plus"] > adx_data["di_minus"]:
            direction = "bullish"
            direction_score = 25
        elif ema_cascade == "bearish" and adx_data["di_minus"] > adx_data["di_plus"]:
            direction = "bearish"
            direction_score = 25
        else:
            direction = "neutral"
            direction_score = 10

        total = min(100, ema_score + price_score + adx_score + direction_score)
        return {
            "direction": direction, "score": total,
            "ema_cascade": ema_cascade, "adx": adx_val, "trending": trending
        }
