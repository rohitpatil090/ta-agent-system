---
name: support_resistance_agent
version: 1.0.0
section: Support & Resistance
fractal_aware: true
---

# SKILL: Support & Resistance Agent

## Purpose
Identify, classify, and score key price levels. Levels are the map — everything else is the territory.

## Level Types
1. **Fresh Level**: Price has NOT returned to this level since creation → highest value
2. **Tested Level**: Touched 2-3 times, still holding → medium value
3. **Broken Level**: Old support becomes resistance (or vice versa) → role reversal
4. **Psychological Level**: Round numbers (100, 500, 1000, 20000) → crowd psychology
5. **Historical Level**: Multi-year highs/lows → maximum institutional attention

## Zone vs Line Principle
```
Levels are ZONES, not exact lines.
A zone = ±0.3% to ±1% around the level depending on asset volatility.
- Volatile assets (Crypto, Small-caps): wider zones
- Stable assets (Large-caps, Indices): tighter zones
```

## Fractal Level Hierarchy
```
Monthly high/low     → Most powerful (years of memory)
Weekly high/low      → Very strong (months of memory)
Daily high/low       → Medium (weeks of memory)
H4/H1 high/low       → Entry-level (days of memory)
```

## Multiple Touch Rule
- 1 touch = level noted
- 2 touches = level confirmed
- 3+ touches = strong zone (but also weakening — liquidity building above/below)
- 5+ touches = likely to break (too many stops accumulated)

## Output Schema
```json
{
  "symbol": "GOLDBEES",
  "major_resistance_levels": [
    {"price": 6250, "timeframe": "monthly", "touches": 3, "freshness": "tested", "strength": 9},
    {"price": 6100, "timeframe": "weekly", "touches": 2, "freshness": "fresh", "strength": 7}
  ],
  "major_support_levels": [
    {"price": 5800, "timeframe": "weekly", "touches": 4, "freshness": "tested", "strength": 8}
  ],
  "current_price_location": "between_sr|at_resistance|at_support|in_no_mans_land",
  "nearest_support": 5800,
  "nearest_resistance": 6100,
  "risk_to_reward_from_support": 2.5,
  "sr_score": 0-10,
  "notes": "string"
}
```

## Scoring Rubric
| Condition | Points |
|-----------|--------|
| Price at fresh HTF support | +4 |
| 3+ timeframe confluence at same zone | +3 |
| Role reversal (old resistance = new support) | +2 |
| Psychological level in zone | +1 |
| Price in no man's land (mid-range) | -3 |
| Level has been tested 5+ times (weakening) | -1 |

## Key Maxim
```
"Fresh support that held on first/second test = highest probability entry zone.
Old levels that have been tested many times = already consumed. Move on."
```
