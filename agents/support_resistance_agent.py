"""Support & Resistance Agent"""
from .base_agent import BaseAgent, AgentResult
import numpy as np


class SupportResistanceAgent(BaseAgent):
    name = "support_resistance"
    weight = 0.10

    def analyze(self, symbol: str, data: dict) -> AgentResult:
        df_d = self.safe_df(data, "daily", 60)
        df_w = self.safe_df(data, "weekly", 30)
        if df_d is None:
            return AgentResult(self.name, symbol, 0, "neutral", "low", {}, "No data")

        current = float(df_d["close"].iloc[-1])
        score = 0
        details = {}

        # Find key levels on daily
        d_supports, d_resistances = self._find_levels(df_d, current)
        details["daily_supports"] = d_supports[:3]
        details["daily_resistances"] = d_resistances[:3]

        # Weekly levels (higher weight)
        if df_w is not None:
            w_supports, w_resistances = self._find_levels(df_w, current)
            details["weekly_supports"] = w_supports[:2]
            details["weekly_resistances"] = w_resistances[:2]
        else:
            w_supports, w_resistances = [], []

        # Nearest support distance
        all_supports = d_supports + w_supports
        all_resistances = d_resistances + w_resistances

        if all_supports:
            nearest_sup = max(all_supports)
            sup_dist = (current - nearest_sup) / current * 100
            details["nearest_support_pct"] = round(sup_dist, 2)
            if sup_dist < 2:
                score += 30  # Very close to support
            elif sup_dist < 5:
                score += 20

        if all_resistances:
            nearest_res = min(all_resistances)
            res_dist = (nearest_res - current) / current * 100
            details["nearest_resistance_pct"] = round(res_dist, 2)
            if res_dist < 2:
                score += 0  # At resistance — bad for longs
            elif res_dist > 8:
                score += 20  # Clear path above
            elif res_dist > 4:
                score += 10

        # Weekly level at support bonus
        if w_supports:
            w_nearest = max(w_supports)
            w_dist = (current - w_nearest) / current * 100
            if w_dist < 3:
                score += 25  # At weekly support — major
            details["weekly_support_nearby"] = w_dist < 3

        # Round number proximity
        round_levels = self._round_numbers(current)
        for lvl in round_levels:
            if abs(lvl - current) / current < 0.01:
                score += 15
                details["at_round_number"] = lvl
                break

        direction = "bullish" if score > 50 else "neutral"
        return AgentResult(
            agent=self.name, symbol=symbol,
            score=round(min(100, score), 1),
            direction=direction,
            conviction=self.score_to_conviction(score),
            details=details,
            notes=f"NearestSup={details.get('nearest_support_pct',0):.2f}%, NearestRes={details.get('nearest_resistance_pct',99):.2f}%"
        )

    def _find_levels(self, df, current):
        """Find swing high/low based support and resistance"""
        highs = df["high"].values
        lows = df["low"].values
        n = len(df)
        lb = max(3, n // 15)

        s_levels = []
        r_levels = []
        for i in range(lb, n - lb):
            if lows[i] == min(lows[max(0, i-lb):i+lb+1]):
                lvl = float(lows[i])
                if lvl < current:
                    s_levels.append(lvl)
            if highs[i] == max(highs[max(0, i-lb):i+lb+1]):
                lvl = float(highs[i])
                if lvl > current:
                    r_levels.append(lvl)

        return sorted(set(s_levels), reverse=True), sorted(set(r_levels))

    def _round_numbers(self, price):
        """Generate nearby round number levels"""
        magnitude = 10 ** (len(str(int(price))) - 2)
        levels = []
        base = (price // magnitude) * magnitude
        for i in range(-3, 4):
            levels.append(base + i * magnitude)
        return levels
