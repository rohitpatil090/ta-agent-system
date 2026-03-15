---
name: liquidity_agent
version: 1.0.0
section: Liquidity
fractal_aware: true
---

# SKILL: Liquidity Agent

## Purpose
Map WHERE liquidity pools sit and HOW smart money hunts them.
Price doesn't move randomly — it seeks and sweeps liquidity before reversing.

## Liquidity Concepts

### Buy-Side Liquidity (BSL)
- Rests ABOVE equal highs, swing highs, resistance levels
- Represents: Stop losses of SHORT sellers + Breakout buy orders
- Smart money target: Run price up, trigger these stops, then reverse DOWN

### Sell-Side Liquidity (SSL)
- Rests BELOW equal lows, swing lows, support levels
- Represents: Stop losses of LONG buyers + Breakdown sell orders
- Smart money target: Push price down, trigger these stops, then reverse UP

### Equal Highs (EQH)
- Two or more swing highs at approximately same price
- = Liquidity magnet above (BSL pool)
- High probability: price will eventually sweep them

### Equal Lows (EQL)
- Two or more swing lows at approximately same price
- = Liquidity magnet below (SSL pool)
- High probability: price will eventually sweep them

## Liquidity Sweep Patterns
```
LONG SETUP (after SSL sweep):
1. Price drops below key support / equal lows
2. WICKS aggressively lower (sweeping stops)
3. CLOSES back above the swept level
4. Bullish candle forms at demand zone
→ Smart money absorbed sell orders. Long entry.

SHORT SETUP (after BSL sweep):
1. Price spikes above key resistance / equal highs
2. WICKS aggressively higher (sweeping stops)
3. CLOSES back below the swept level
4. Bearish candle forms at supply zone
→ Smart money absorbed buy orders. Short entry.
```

## Stop Hunt Detection
```
Classic stop hunt signs:
- Wick extends 50%+ beyond key level but closes on other side
- High volume on the wick candle
- Quick reversal within 1-3 candles
- News event used as cover (but price was already positioned)
```

## Output Schema
```json
{
  "symbol": "BTCUSDT",
  "bsl_levels": [
    {"price": 98500, "type": "equal_highs", "strength": "strong", "timeframe": "4H"}
  ],
  "ssl_levels": [
    {"price": 91000, "type": "equal_lows", "strength": "strong", "timeframe": "daily"}
  ],
  "sweep_detected": true|false,
  "sweep_type": "bsl_swept|ssl_swept",
  "sweep_timeframe": "4H",
  "swept_level": 91000,
  "close_after_sweep": "above|below",
  "reversal_confirmed": true|false,
  "nearest_bsl": 98500,
  "nearest_ssl": 91000,
  "imbalance_above": [{"from": 96000, "to": 97500}],
  "imbalance_below": [{"from": 92000, "to": 92800}],
  "liquidity_bias": "hunting_ssl|hunting_bsl|neutral",
  "liquidity_score": 0-10,
  "notes": "string"
}
```

## Scoring
| Condition | Points |
|-----------|--------|
| Recent SSL/BSL sweep with close back | +4 |
| Sweep at HTF demand/supply zone | +3 |
| Equal highs/lows clearly visible | +2 |
| Imbalance (FVG) above/below current price | +2 |
| Price currently AT liquidity level | -1 (wait for sweep) |
| No clear liquidity pools visible | 0 |

## Maxim
```
"Smart money hunts liquidity first. The equal highs and equal lows on your chart
are not resistance — they are targets. Price WILL go there to hunt stops.
Trade AFTER the hunt, not before it."
```
