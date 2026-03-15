"""Liquidity Agent — BSL/SSL, equal highs/lows, sweep detection"""
from .base_agent import BaseAgent, AgentResult
import numpy as np
import pandas as pd


class LiquidityAgent(BaseAgent):
    name = "liquidity"
    weight = 0.08

    def analyze(self, symbol: str, data: dict) -> AgentResult:
        df_daily = self.safe_df(data, "daily", 50)
        df_weekly = self.safe_df(data, "weekly", 20)

        if df_daily is None:
            return AgentResult(self.name, symbol, 0, "neutral", "low", {}, "No data")

        current_price = float(df_daily["close"].iloc[-1])
        score = 0
        details = {}

        # 1. Find equal highs (BSL) and equal lows (SSL)
        bsl, ssl = self._find_liquidity_pools(df_daily, current_price)
        details["bsl_levels"] = bsl
        details["ssl_levels"] = ssl

        # 2. Detect recent sweep
        sweep = self._detect_sweep(df_daily)
        details["sweep_detected"] = sweep["detected"]
        details["sweep_direction"] = sweep["direction"]
        details["reversal_after_sweep"] = sweep["reversal"]

        # Scoring
        if sweep["detected"] and sweep["reversal"]:
            score += 35  # Sweep + reversal = highest quality
            direction = "bullish" if sweep["direction"] == "SSL_swept" else "bearish"
        else:
            direction = "neutral"

        # Nearby unswept pool
        nearest_ssl = min(ssl, key=lambda x: abs(x - current_price)) if ssl else None
        nearest_bsl = min(bsl, key=lambda x: abs(x - current_price)) if bsl else None

        if nearest_ssl and abs(nearest_ssl - current_price) / current_price < 0.03:
            score += 20  # Within 3% of SSL
            details["likely_draw"] = "SSL"
        elif nearest_bsl and abs(nearest_bsl - current_price) / current_price < 0.03:
            score += 20
            details["likely_draw"] = "BSL"
        else:
            details["likely_draw"] = "unclear"

        # Equal highs/lows bonus
        eq_highs = self._find_equal_levels(df_daily["high"], tolerance=0.003)
        eq_lows = self._find_equal_levels(df_daily["low"], tolerance=0.003)
        if eq_highs or eq_lows:
            score += 20
        details["equal_highs_count"] = len(eq_highs)
        details["equal_lows_count"] = len(eq_lows)

        # Weekly confluence
        if df_weekly is not None:
            w_sweep = self._detect_sweep(df_weekly)
            if w_sweep["detected"]:
                score += 25  # Weekly sweep is powerful
                details["weekly_sweep"] = w_sweep

        score = min(100, score)
        return AgentResult(
            agent=self.name, symbol=symbol,
            score=round(score, 1),
            direction=direction,
            conviction=self.score_to_conviction(score),
            details=details,
            notes=f"Sweep={sweep['detected']}, Draw={details.get('likely_draw')}, EQH={len(eq_highs)}, EQL={len(eq_lows)}"
        )

    def _find_liquidity_pools(self, df, current_price):
        """Find BSL above and SSL below current price"""
        highs = df["high"].values
        lows = df["low"].values
        n = len(df)
        lookback = 5

        swing_highs = [float(highs[i]) for i in range(lookback, n - lookback)
                       if highs[i] >= max(highs[max(0, i-lookback):i+lookback+1]) * 0.999
                       and highs[i] > current_price]
        swing_lows = [float(lows[i]) for i in range(lookback, n - lookback)
                      if lows[i] <= min(lows[max(0, i-lookback):i+lookback+1]) * 1.001
                      and lows[i] < current_price]

        return sorted(set(swing_highs)), sorted(set(swing_lows), reverse=True)

    def _detect_sweep(self, df) -> dict:
        """Detect liquidity sweep: new high/low followed by immediate reversal"""
        if len(df) < 5:
            return {"detected": False, "direction": "none", "reversal": False}

        recent = df.iloc[-5:]
        prev_high = float(df["high"].iloc[-6:-2].max()) if len(df) > 6 else float(df["high"].max())
        prev_low = float(df["low"].iloc[-6:-2].min()) if len(df) > 6 else float(df["low"].min())

        last_high = float(recent["high"].max())
        last_low = float(recent["low"].min())
        last_close = float(recent["close"].iloc[-1])
        last_open = float(recent["open"].iloc[-1])

        # BSL sweep: took out prior highs but closed back below
        if last_high > prev_high and last_close < prev_high:
            reversal = last_close < last_open  # Bearish close after sweep
            return {"detected": True, "direction": "BSL_swept", "reversal": reversal}

        # SSL sweep: took out prior lows but closed back above
        if last_low < prev_low and last_close > prev_low:
            reversal = last_close > last_open  # Bullish close after sweep
            return {"detected": True, "direction": "SSL_swept", "reversal": reversal}

        return {"detected": False, "direction": "none", "reversal": False}

    def _find_equal_levels(self, series, tolerance=0.003) -> list:
        """Find price levels that appear multiple times (equal highs/lows)"""
        vals = series.values
        equals = []
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                if abs(vals[i] - vals[j]) / vals[i] < tolerance:
                    equals.append(round(float(vals[i]), 4))
                    break
        return list(set(equals))
