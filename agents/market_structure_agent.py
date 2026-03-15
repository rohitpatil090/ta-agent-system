"""Market Structure Agent — HH/HL/LH/LL detection across timeframes"""
from .base_agent import BaseAgent, AgentResult
import pandas as pd
import numpy as np


class MarketStructureAgent(BaseAgent):
    name = "market_structure"
    weight = 0.12

    def analyze(self, symbol: str, data: dict) -> AgentResult:
        scores = {}
        structures = {}

        for tf in ["monthly", "weekly", "daily"]:
            df = self.safe_df(data, tf, 30)
            if df is None:
                structures[tf] = "unknown"
                scores[tf] = 0
                continue
            struct, s = self._detect_structure(df)
            structures[tf] = struct
            scores[tf] = s

        # Fractal nesting bonus
        nesting_bonus = 0
        vals = list(structures.values())
        if vals.count("uptrend") == 3:
            nesting_bonus = 15
        elif vals.count("downtrend") == 3:
            nesting_bonus = 15
        elif vals.count("uptrend") >= 2 or vals.count("downtrend") >= 2:
            nesting_bonus = 7

        raw_score = (
            scores.get("monthly", 0) * 0.4 +
            scores.get("weekly", 0) * 0.35 +
            scores.get("daily", 0) * 0.25
        )
        final_score = min(100, raw_score + nesting_bonus)

        # Determine dominant direction
        up_count = vals.count("uptrend")
        dn_count = vals.count("downtrend")
        direction = "bullish" if up_count > dn_count else ("bearish" if dn_count > up_count else "neutral")

        return AgentResult(
            agent=self.name,
            symbol=symbol,
            score=round(final_score, 1),
            direction=direction,
            conviction=self.score_to_conviction(final_score),
            details={
                "monthly_structure": structures.get("monthly"),
                "weekly_structure": structures.get("weekly"),
                "daily_structure": structures.get("daily"),
                "fractal_nested": nesting_bonus > 0
            },
            notes=f"Structures: {structures}. Nesting bonus: {nesting_bonus}"
        )

    def _detect_structure(self, df: pd.DataFrame) -> tuple:
        """Return (structure_label, score 0-100)"""
        highs = df["high"].values
        lows = df["low"].values
        n = len(highs)
        lookback = max(3, n // 10)

        # Find swing highs and lows
        swing_h_idx = [i for i in range(lookback, n - lookback)
                       if highs[i] == max(highs[i - lookback:i + lookback + 1])]
        swing_l_idx = [i for i in range(lookback, n - lookback)
                       if lows[i] == min(lows[i - lookback:i + lookback + 1])]

        if len(swing_h_idx) < 2 or len(swing_l_idx) < 2:
            return "range", 30

        recent_highs = [highs[i] for i in swing_h_idx[-3:]]
        recent_lows = [lows[i] for i in swing_l_idx[-3:]]

        hh = all(recent_highs[i] < recent_highs[i + 1] for i in range(len(recent_highs) - 1))
        hl = all(recent_lows[i] < recent_lows[i + 1] for i in range(len(recent_lows) - 1))
        lh = all(recent_highs[i] > recent_highs[i + 1] for i in range(len(recent_highs) - 1))
        ll = all(recent_lows[i] > recent_lows[i + 1] for i in range(len(recent_lows) - 1))

        if hh and hl:
            return "uptrend", 85
        elif lh and ll:
            return "downtrend", 85
        elif hh and not hl:
            return "uptrend", 55  # HH but HL failing — weakening
        elif ll and not lh:
            return "downtrend", 55
        else:
            return "range", 35
