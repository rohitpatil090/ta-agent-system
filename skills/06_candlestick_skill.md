---
name: candlestick_agent
version: 1.0.0
section: Candlestick Behaviour
fractal_aware: true
---

# SKILL: Candlestick Behaviour Agent

## Purpose
Read the STORY each candle tells. The close is the verdict. Context is everything.

## Key Patterns (Context-Required)
### Bullish Patterns
- **Bullish Engulfing**: Large bull candle engulfs previous bear candle body → buying conviction
- **Pin Bar / Hammer**: Long lower wick, small body, near support → rejection of lower prices
- **Morning Star**: 3-candle reversal (bear + doji/small + bull) at demand/support
- **Inside Bar**: Range contraction → energy coiling before breakout

### Bearish Patterns  
- **Bearish Engulfing**: Large bear candle engulfs previous bull candle → selling conviction
- **Shooting Star**: Long upper wick near resistance → rejection of higher prices
- **Evening Star**: 3-candle reversal at supply/resistance
- **Bearish Pin Bar**: Long upper wick = trapped bulls

### Neutral/Decision Patterns
- **Doji**: Open ≈ Close → indecision (direction depends on location)
- **Inside Bar**: Compression → look for breakout direction

## Context Rules (CRITICAL)
```
A bullish engulfing at RESISTANCE = TRAP (ignore or fade)
A bullish engulfing at SUPPORT/DEMAND = HIGH PROBABILITY (act on it)

A pin bar in the middle of a range = NOISE
A pin bar at a KEY LEVEL = SIGNAL

"The close tells the truth" — a candle that closes strong shows conviction.
A candle with a long wick shows REJECTION and TRAPPED TRADERS.
```

## Output Schema
```json
{
  "symbol": "HDFC",
  "timeframe_analyzed": "daily",
  "last_candle_pattern": "bullish_engulfing|bearish_engulfing|pin_bar|inside_bar|doji|...",
  "candle_at_key_level": true|false,
  "key_level_type": "demand|supply|support|resistance|trendline",
  "candle_conviction": "strong|moderate|weak",
  "wick_analysis": {
    "upper_wick_pct": 15,
    "lower_wick_pct": 5,
    "body_pct": 80
  },
  "pattern_context": "at_support|at_resistance|in_middle|breakout|breakdown",
  "signal": "bullish|bearish|neutral|noise",
  "candle_score": 0-10,
  "notes": "string"
}
```

## Scoring Rubric
| Condition | Points |
|-----------|--------|
| Strong pattern at key HTF level | +4 |
| Pattern aligns with trend direction | +2 |
| High body-to-wick ratio (conviction) | +2 |
| Volume confirms candle pattern | +2 |
| Pattern in middle of range | -3 |
| Pattern against dominant trend | -2 |
| Candle pattern without context | 0 (neutral, no edge) |
