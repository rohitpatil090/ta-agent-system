"""Volume Analysis Agent"""
from .base_agent import BaseAgent, AgentResult
import numpy as np


class VolumeAgent(BaseAgent):
    name = "volume"
    weight = 0.10

    def analyze(self, symbol: str, data: dict) -> AgentResult:
        df = self.safe_df(data, "daily")
        if df is None:
            return AgentResult(self.name, symbol, 0, "neutral", "low", {}, "No data")

        close = df["close"]
        volume = df["volume"]
        score = 0
        details = {}

        avg_vol = self.vol_avg(df, 20)
        curr_vol = float(volume.iloc[-1])
        vol_ratio = curr_vol / avg_vol if avg_vol > 0 else 1.0
        details["vol_ratio"] = round(vol_ratio, 2)
        details["avg_vol_20"] = round(avg_vol, 0)

        # 1. Trend volume alignment (last 10 candles: up days vs down days)
        last10 = df.iloc[-10:]
        up_days = last10[last10["close"] > last10["open"]]
        dn_days = last10[last10["close"] < last10["open"]]
        up_vol = float(up_days["volume"].mean()) if len(up_days) > 0 else 0
        dn_vol = float(dn_days["volume"].mean()) if len(dn_days) > 0 else 0

        # Determine trend from close movement
        price_up = float(close.iloc[-1]) > float(close.iloc[-10])
        trend_vol_aligned = (price_up and up_vol > dn_vol) or (not price_up and dn_vol > up_vol)
        details["trend_vol_aligned"] = trend_vol_aligned
        if trend_vol_aligned:
            score += 25

        # 2. Dry pullback check
        last5 = df.iloc[-5:]
        if float(close.iloc[-1]) > float(close.iloc[-6]):
            # In uptrend context — check if pullback candles had low volume
            pullback_candles = last5[last5["close"] < last5["open"]]
            if len(pullback_candles) > 0:
                pb_vol = float(pullback_candles["volume"].mean())
                dry = pb_vol < avg_vol * 0.8
                details["pullback_vol_dry"] = dry
                if dry:
                    score += 25
            else:
                details["pullback_vol_dry"] = True
                score += 15  # All up — no pullback needed
        else:
            details["pullback_vol_dry"] = False

        # 3. Climax volume detection (last 3 bars, very high volume at extreme)
        recent_high = float(df["high"].iloc[-5:].max())
        recent_low = float(df["low"].iloc[-5:].min())
        all_time_context = float(df["high"].max())
        near_extreme = (recent_high / all_time_context) > 0.97 or (recent_low / float(df["low"].min())) < 1.03
        climax = vol_ratio > 3.0 and near_extreme
        details["climax_detected"] = climax
        if not climax:
            score += 20

        # 4. OBV trend
        obv = self.obv(df)
        obv_trend = "up" if obv.iloc[-1] > obv.iloc[-10] else "down"
        details["obv_trend"] = obv_trend
        price_trend = "up" if float(close.iloc[-1]) > float(close.iloc[-10]) else "down"
        if obv_trend == price_trend:
            score += 15

        # 5. Current volume check
        if vol_ratio >= 1.5:
            score += 15
        elif vol_ratio >= 1.0:
            score += 8

        direction = "bullish" if (trend_vol_aligned and price_up) else ("bearish" if (trend_vol_aligned and not price_up) else "neutral")

        return AgentResult(
            agent=self.name, symbol=symbol,
            score=round(min(100, score), 1),
            direction=direction,
            conviction=self.score_to_conviction(score),
            details=details,
            notes=f"VolRatio={vol_ratio:.2f}, OBV={obv_trend}, Climax={climax}, TrendAligned={trend_vol_aligned}"
        )
