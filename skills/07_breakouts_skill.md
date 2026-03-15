---
name: breakouts_agent
version: 1.0.0
section: Breakouts & Breakdowns
fractal_aware: true
---

# SKILL: Breakouts & Breakdowns Agent

## Purpose
Distinguish REAL breakouts from FAKEOUTS. This is where most retail traders get trapped.

## Breakout Types
1. **Range Breakout**: Price escapes a horizontal consolidation zone
2. **Trendline Break**: Price breaks a key diagonal support/resistance
3. **Support Breakdown**: Key support fails → new downtrend begins
4. **Resistance Breakout**: Key resistance clears → new uptrend accelerates
5. **Pattern Breakout**: Triangle, flag, wedge resolves directionally

## Real vs Fake — The Test Battery
```
REAL Breakout Checklist:
✅ Closes ABOVE resistance (not just pierces)
✅ Volume on breakout candle > 20-day average
✅ HTF structure confirms direction (trend-aligned)
✅ Retest of broken level holds (old resistance = new support)
✅ Multiple timeframe confirmation
✅ Breakout from multi-week/month range = more powerful

FAKE Breakout (Bull Trap / Bear Trap) Signals:
❌ Close back below resistance same session
❌ Volume dry on breakout candle
❌ HTF trend opposes breakout direction
❌ Breakout near major HTF resistance/supply zone
❌ 3rd or 4th test of level (exhaustion more likely)
❌ Breakout in low liquidity (pre-market, thin volume hours)
```

## The Retest Entry (Highest Probability)
```
1. Price breaks out of key level with volume
2. Price pulls back to retest that level
3. Level HOLDS (candle confirmation)
4. Enter on confirmation with stop below the level
→ This is the SAFEST breakout entry. Avoids chasing.
```

## Output Schema
```json
{
  "symbol": "INFY",
  "breakout_detected": true|false,
  "breakdown_detected": true|false,
  "breakout_type": "range|trendline|pattern|support|resistance",
  "breakout_direction": "bullish|bearish",
  "breakout_level": 1850,
  "volume_confirmed": true|false,
  "volume_ratio": 2.3,
  "htf_aligned": true|false,
  "retest_opportunity": true|false,
  "retest_level": 1850,
  "trap_probability": "high|medium|low",
  "trap_signals": ["volume_dry", "htf_resistance_above"],
  "breakout_score": 0-10,
  "action": "enter_now|wait_retest|avoid_trap|monitor",
  "notes": "string"
}
```

## Scoring Rubric
| Condition | Points |
|-----------|--------|
| Volume > 2x average on breakout | +3 |
| HTF trend aligned with breakout | +3 |
| Clean close above/below level (no tail) | +2 |
| First break of this level (fresh) | +2 |
| Retest confirmed and held | +2 |
| Volume dry on breakout | -3 |
| 3rd+ test of level | -2 |
| Counter-trend breakout | -2 |

## Maxim
```
"Real or trap? Volume and close answer that question.
A breakout without volume is a whisper, not a shout."
```
