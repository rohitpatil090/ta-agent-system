from agents.base_agent import BaseAgent, AgentResult

class ChartSetupAgent(BaseAgent):
    def __init__(self):
        super().__init__("chart_setup", weight=0.8)

    def analyze(self, symbol, market, data) -> AgentResult:
        score = 0
        notes = []

        # Pull candles for each timeframe
        monthly = self.get_candles(data, "monthly")
        weekly  = self.get_candles(data, "weekly")
        daily   = self.get_candles(data, "daily")
        h4      = self.get_candles(data, "h4")

        tf_bias = {}
        tf_scores = {}

        for tf_name, candles in [("monthly", monthly), ("weekly", weekly), ("daily", daily)]:
            if not candles: continue
            sp = self.swing_points(candles, window=3)
            structure = self.market_structure(sp["highs"], sp["lows"])
            tf_bias[tf_name] = structure
            if structure == "BULLISH":   tf_scores[tf_name] = 1
            elif structure == "BEARISH": tf_scores[tf_name] = -1
            else:                        tf_scores[tf_name] = 0

        # Timeframe clarity score (25 pts)
        if len(tf_scores) >= 3:
            score += 25

        # Clean candles check (20 pts)
        clean_count = 0
        if daily:
            for c in daily[-5:]:
                if self.is_clean(c): clean_count += 1
            if clean_count >= 4:
                score += 20
                notes.append("Clean daily candles present")
            elif clean_count >= 2:
                score += 12
                notes.append("Some clean candles")
            else:
                notes.append("Choppy candles — caution")

        # Bias alignment (25 pts)
        bias_values = list(tf_scores.values())
        if all(v == 1 for v in bias_values):
            score += 25
            top_down_bias = "BULLISH"
            notes.append("Full bullish alignment")
        elif all(v == -1 for v in bias_values):
            score += 25
            top_down_bias = "BEARISH"
            notes.append("Full bearish alignment")
        elif sum(1 for v in bias_values if v == 1) >= 2:
            score += 15
            top_down_bias = "BULLISH"
            notes.append("Mostly bullish alignment")
        elif sum(1 for v in bias_values if v == -1) >= 2:
            score += 15
            top_down_bias = "BEARISH"
            notes.append("Mostly bearish alignment")
        else:
            top_down_bias = "NEUTRAL"
            notes.append("Conflicting timeframes")

        # Volume available (15 pts)
        if daily and daily[-1].get("volume", 0) > 0:
            score += 15

        # Wyckoff stage (15 pts) — simplified
        wyckoff = self._detect_wyckoff(monthly, weekly)
        if wyckoff in ["Markup", "Markdown"]:
            score += 15
        elif wyckoff in ["Accumulation", "Distribution"]:
            score += 10

        final_score = min(score, 100)
        bias = top_down_bias if final_score >= 60 else "NEUTRAL"

        return AgentResult(
            agent_name=self.name, symbol=symbol, market=market,
            score=final_score, bias=bias,
            confidence="HIGH" if final_score >= 80 else "MEDIUM" if final_score >= 60 else "LOW",
            signals={
                "tf_bias": tf_bias,
                "clean_candles": clean_count,
                "wyckoff_stage": wyckoff,
                "top_down_bias": top_down_bias,
            },
            notes=" | ".join(notes)
        )

    def _detect_wyckoff(self, monthly, weekly):
        if not monthly or len(monthly) < 3: return "Unknown"
        last3 = monthly[-3:]
        closes = [c["close"] for c in last3]
        if closes[-1] > closes[-2] > closes[-3]: return "Markup"
        if closes[-1] < closes[-2] < closes[-3]: return "Markdown"
        if closes[-2] < closes[-1] and closes[-1] < closes[0]: return "Accumulation"
        return "Distribution"
