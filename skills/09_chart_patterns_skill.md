---
name: chart_patterns_agent
version: 1.0.0
section: Chart Patterns
fractal_aware: true
---

# SKILL: Chart Patterns Agent

## Core Principle: Pattern + Context ONLY
A pattern without context = decoration. With context = signal.

## Continuation Patterns
- **Flag & Pole**: Sharp move (pole) + tight consolidation (flag) → continuation
- **Ascending Triangle**: Flat top + rising lows → breakout bullish (usually)
- **Descending Triangle**: Flat bottom + falling highs → breakdown bearish (usually)
- **Rectangle**: Horizontal channel between flat support and resistance
- **Cup & Handle**: Rounded bottom + small pullback → bullish continuation
- **Pennant**: Symmetrical triangle after strong move → continuation

## Reversal Patterns
- **Head & Shoulders (H&S)**: Left shoulder + head + right shoulder → bearish reversal
- **Inverse H&S**: Bullish reversal at lows
- **Double Top**: Two equal highs at resistance → distribution
- **Double Bottom**: Two equal lows at support → accumulation
- **Triple Top/Bottom**: Even stronger reversal signal

## Context Requirements
```
For CONTINUATION patterns to be valid:
- Must form AFTER a strong trending move
- Volume must dry during consolidation
- Breakout must have volume confirmation

For REVERSAL patterns to be valid:
- Must form at significant HTF support/resistance
- Volume must show climax on the last push
- Neckline break must be confirmed with volume
- Better if preceded by divergence
```

## Output Schema
```json
{
  "symbol": "BANKNIFTY",
  "pattern_detected": "ascending_triangle|flag|h_and_s|double_top|...|none",
  "pattern_type": "continuation|reversal|none",
  "pattern_direction": "bullish|bearish",
  "pattern_completion": 75,
  "breakout_level": 48500,
  "target": 52000,
  "invalidation_level": 45000,
  "context_valid": true|false,
  "context_notes": "At weekly resistance. Pattern needs volume on break.",
  "volume_during_pattern": "declining|increasing|neutral",
  "time_in_pattern": "3 weeks",
  "pattern_score": 0-10,
  "action": "watch_for_break|already_broke|invalidated|forming",
  "notes": "string"
}
```

## Scoring
| Condition | Points |
|-----------|--------|
| Pattern at HTF key zone | +3 |
| Volume declining during consolidation | +2 |
| Pattern in trend direction | +2 |
| Clean symmetry and proportion | +1 |
| Volume confirms breakout | +2 |
| Pattern forming against HTF trend | -3 |
| Pattern stretched/distorted | -1 |
| No volume context | -1 |

## Maxim
```
"Pattern with context only. A perfect H&S in a strong uptrend = likely failed reversal.
A flag after a pole = continuation gift. Context is the difference between noise and signal."
```
