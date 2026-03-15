from agents.base_agent import BaseAgent, AgentResult

class LiquidityAgent(BaseAgent):
    def __init__(self):
        super().__init__("liquidity", weight=1.3)

    def analyze(self, symbol, market, data) -> AgentResult:
        score = 0
        notes = []
        daily   = self.get_candles(data, "daily")
        weekly  = self.get_candles(data, "weekly")
        h4      = self.get_candles(data, "h4")
        if not daily or len(daily) < 20:
            return AgentResult(self.name, symbol, market, 0, "NEUTRAL", "LOW", {}, "Insufficient data")

        # Identify swing highs/lows for liquidity mapping
        daily_sp = self.swing_points(daily[-60:], window=5)
        high_prices = [h["price"] for h in daily_sp["highs"]]
        low_prices  = [l["price"] for l in daily_sp["lows"]]

        # Equal highs (BSL) & Equal lows (SSL)
        eq_highs = self.equal_levels(high_prices, tolerance=0.003)
        eq_lows  = self.equal_levels(low_prices,  tolerance=0.003)

        bsl = eq_highs[0][0] if eq_highs else (max(high_prices) if high_prices else None)
        ssl = eq_lows[0][0]  if eq_lows  else (min(low_prices)  if low_prices  else None)

        # Score liquidity pool identification (25 pts)
        if eq_highs: score += 15; notes.append(f"BSL (EQH) at ~{bsl:.2f}")
        elif bsl:    score += 8;  notes.append(f"BSL at {bsl:.2f}")
        if eq_lows:  score += 15; notes.append(f"SSL (EQL) at ~{ssl:.2f}")
        elif ssl:    score += 8;  notes.append(f"SSL at {ssl:.2f}")

        # Sweep detection (25 pts)
        sweep_type = "NONE"; sweep_level = None
        current_price = daily[-1]["close"]
        last_candle   = daily[-1]

        if bsl and last_candle["high"] > bsl and last_candle["close"] < bsl:
            sweep_type = "BSL_SWEEP"; sweep_level = bsl; score += 25
            notes.append(f"BSL SWEEP detected at {bsl:.2f} — bearish reversal possible")
        elif ssl and last_candle["low"] < ssl and last_candle["close"] > ssl:
            sweep_type = "SSL_SWEEP"; sweep_level = ssl; score += 25
            notes.append(f"SSL SWEEP detected at {ssl:.2f} — bullish reversal possible")
        elif bsl and abs(current_price - bsl) / bsl < 0.005:
            sweep_type = "APPROACHING_BSL"; score += 10
            notes.append(f"Approaching BSL at {bsl:.2f}")
        elif ssl and abs(current_price - ssl) / ssl < 0.005:
            sweep_type = "APPROACHING_SSL"; score += 10
            notes.append(f"Approaching SSL at {ssl:.2f}")

        # Reversal candle after sweep (20 pts)
        reversal_candle = "NONE"
        if sweep_type in ["BSL_SWEEP", "SSL_SWEEP"]:
            if sweep_type == "SSL_SWEEP" and self.is_bullish(last_candle) and self.body_pct(last_candle) > 0.5:
                reversal_candle = "BULLISH_REVERSAL"; score += 20
                notes.append("Strong bullish reversal candle post-sweep")
            elif sweep_type == "BSL_SWEEP" and self.is_bearish(last_candle) and self.body_pct(last_candle) > 0.5:
                reversal_candle = "BEARISH_REVERSAL"; score += 20
                notes.append("Strong bearish reversal candle post-sweep")

        # HTF liquidity alignment (20 pts)
        if weekly and len(weekly) >= 10:
            weekly_sp = self.swing_points(weekly[-20:], window=3)
            weekly_highs = [h["price"] for h in weekly_sp["highs"]]
            weekly_lows  = [l["price"] for l in weekly_sp["lows"]]
            if bsl in weekly_highs or any(abs(bsl-wh)/wh < 0.01 for wh in weekly_highs):
                score += 10; notes.append("BSL aligns with weekly swing high")
            if ssl in weekly_lows or any(abs(ssl-wl)/wl < 0.01 for wl in weekly_lows):
                score += 10; notes.append("SSL aligns with weekly swing low")

        # Determine final bias
        if sweep_type == "SSL_SWEEP": bias = "BULLISH"
        elif sweep_type == "BSL_SWEEP": bias = "BEARISH"
        elif sweep_type == "APPROACHING_BSL": bias = "BEARISH"
        elif sweep_type == "APPROACHING_SSL": bias = "BULLISH"
        else: bias = "NEUTRAL"

        target = bsl if bias == "BULLISH" else ssl if bias == "BEARISH" else None

        return AgentResult(
            agent_name=self.name, symbol=symbol, market=market,
            score=min(score,100), bias=bias,
            confidence="HIGH" if score>=80 else "MEDIUM" if score>=60 else "LOW",
            signals={
                "bsl": bsl, "ssl": ssl,
                "equal_highs": eq_highs[:3], "equal_lows": eq_lows[:3],
                "sweep_type": sweep_type, "sweep_level": sweep_level,
                "reversal_candle": reversal_candle,
                "target_after_sweep": target,
            },
            notes=" | ".join(notes)
        )
