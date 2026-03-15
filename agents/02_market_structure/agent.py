from agents.base_agent import BaseAgent, AgentResult

class MarketStructureAgent(BaseAgent):
    def __init__(self):
        super().__init__("market_structure", weight=1.2)

    def analyze(self, symbol, market, data) -> AgentResult:
        score = 0
        notes = []
        structures = {}

        timeframes = [("monthly", 3), ("weekly", 4), ("daily", 5)]
        for tf, win in timeframes:
            candles = self.get_candles(data, tf)
            if len(candles) < win*3: continue
            sp = self.swing_points(candles, window=win)
            structure = self.market_structure(sp["highs"], sp["lows"])
            structures[tf] = {"structure": structure, "highs": sp["highs"][-2:], "lows": sp["lows"][-2:]}

        # Score structure clarity
        all_structures = [v["structure"] for v in structures.values()]
        if len(all_structures) >= 3: score += 25

        # All aligned bullish/bearish
        if all(s == "BULLISH" for s in all_structures):
            score += 25; overall = "BULLISH"; notes.append("Full HH-HL structure")
        elif all(s == "BEARISH" for s in all_structures):
            score += 25; overall = "BEARISH"; notes.append("Full LH-LL structure")
        elif all_structures.count("BULLISH") >= 2:
            score += 15; overall = "BULLISH"; notes.append("Majority bullish structure")
        elif all_structures.count("BEARISH") >= 2:
            score += 15; overall = "BEARISH"; notes.append("Majority bearish structure")
        else:
            overall = "NEUTRAL"; notes.append("Mixed structure — range")

        # BOS / CHoCH detection
        daily_candles = self.get_candles(data, "daily")
        bos_type = self._detect_bos(daily_candles)
        if bos_type == "BOS":
            score += 25; notes.append("BOS confirmed on daily")
        elif bos_type == "CHoCH":
            score += 10; notes.append("CHoCH detected — potential reversal")

        # Equal highs/lows (liquidity flags)
        if daily_candles:
            sp = self.swing_points(daily_candles, window=5)
            eq_highs = self.equal_levels([h["price"] for h in sp["highs"]])
            eq_lows  = self.equal_levels([l["price"] for l in sp["lows"]])
            if eq_highs: notes.append(f"Equal highs detected at ~{eq_highs[0][0]:.2f}")
            if eq_lows:  notes.append(f"Equal lows detected at ~{eq_lows[0][0]:.2f}")

        # Key levels
        key_high = structures.get("weekly", {}).get("highs", [{}])[-1].get("price")
        key_low  = structures.get("weekly", {}).get("lows", [{}])[-1].get("price")

        score = min(score + 10, 100)  # base clarity bonus

        return AgentResult(
            agent_name=self.name, symbol=symbol, market=market,
            score=min(score,100), bias=overall,
            confidence="HIGH" if score>=80 else "MEDIUM" if score>=60 else "LOW",
            signals={"structures": structures, "bos_type": bos_type, "key_high": key_high, "key_low": key_low},
            notes=" | ".join(notes)
        )

    def _detect_bos(self, candles):
        if len(candles) < 10: return "UNKNOWN"
        sp = self.swing_points(candles[-30:], window=4)
        if len(sp["highs"]) >= 2 and len(sp["lows"]) >= 2:
            last_close = candles[-1]["close"]
            if last_close > sp["highs"][-2]["price"]: return "BOS"
            if last_close < sp["lows"][-2]["price"]:  return "BOS_DOWN"
            prev_trend = self.market_structure(sp["highs"][:-1], sp["lows"][:-1])
            curr_trend = self.market_structure(sp["highs"], sp["lows"])
            if prev_trend == "BEARISH" and curr_trend == "BULLISH": return "CHoCH"
            if prev_trend == "BULLISH" and curr_trend == "BEARISH": return "CHoCH"
        return "NONE"
