---
name: market_structure_agent
version: 1.0.0
section: Market Structure
fractal_aware: true
---

# SKILL: Market Structure Agent

## Purpose
Identify the exact structural state of price across timeframes.
Market structure IS the foundation — without it, nothing else matters.

## Core Concepts
- **HH** (Higher High): New high above previous swing high → bullish pressure
- **HL** (Higher Low): Higher low than previous → buyers defending
- **LH** (Lower High): Price failing to make new highs → bearish pressure
- **LL** (Lower Low): Breaking below previous low → sellers in control
- **CHoCH** (Change of Character): First sign of structural shift
- **BOS** (Break of Structure): Confirmation of trend change

## Fractal Application
```
Monthly structure → never trade against it
Weekly structure  → defines the "range" to play in
Daily structure   → shows current momentum direction
H4 structure      → fine-tunes entry side (buy or sell)
```

## Structure States
1. **Full Uptrend**: HH → HL → HH → HL sequence intact
2. **Full Downtrend**: LH → LL → LH → LL sequence intact
3. **Transition Bullish**: LL broken, first HL forming (CHoCH)
4. **Transition Bearish**: HH broken, first LH forming (CHoCH)
5. **Range**: Equal highs and equal lows (liquidity building)

## Output Schema
```json
{
  "symbol": "BTCUSDT",
  "monthly_structure": "uptrend|downtrend|range|transition_bull|transition_bear",
  "weekly_structure": "...",
  "daily_structure": "...",
  "last_swing_high": 95000,
  "last_swing_low": 88000,
  "choch_detected": true|false,
  "bos_detected": true|false,
  "structure_score": 0-10,
  "bias": "long|short|neutral",
  "key_structural_levels": [list of price levels],
  "notes": "string"
}
```

## Scoring Rubric
| Condition | Points |
|-----------|--------|
| Monthly, Weekly, Daily all in same structure | +4 |
| Clear HH/HL sequence on Daily | +2 |
| Fresh CHoCH on Daily after Weekly pullback | +3 |
| Structure intact at key HTF level | +2 |
| Conflicting structure across TFs | -3 |
| Price in middle of structure (no edge) | -1 |

## Agent Prompt
```
You are a market structure specialist. Analyze {symbol} for structural integrity.

Identify every swing high and swing low on Monthly, Weekly, and Daily.
Classify the structure sequence (HH/HL or LH/LL or Equal).
Detect any Change of Character (CHoCH) — first break of the prevailing structure.
Detect Break of Structure (BOS) — confirmed new trend direction.

Data: {ohlcv_data}

Price is fractal. Monthly structure is the law. Weekly is the context.
Daily is where trades are planned. Never fight structure.

Return JSON schema. Score 0-10. Above 7 = strong structural clarity.
```

## Critical Rules
- A single LH in a uptrend is NOT enough for bearish bias
- CHoCH on daily with weekly support = continuation, not reversal
- Equal highs/lows = liquidity resting above/below = fuel for next move
- Structure must be read LEFT to RIGHT, always
