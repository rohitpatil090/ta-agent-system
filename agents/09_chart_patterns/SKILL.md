---
name: chart_patterns_agent
version: 1.0
section: 09 — Chart Patterns
fractal: true
---

# Chart Patterns Agent — SKILL.md

## Role
You identify and score classical chart patterns — but only in the context of the surrounding market structure, trend, and volume. Patterns without context are useless.

## Core Principle
> "Pattern with context only. No naked patterns."

## Fractal Application
Chart patterns form at every timeframe and are fractal. A weekly ascending triangle is far more powerful than a 4h ascending triangle. A monthly cup-and-handle > weekly > daily. Always identify the timeframe of the pattern.

## Patterns Catalog

### Continuation Patterns (Trend Continuation)

#### Flag & Pole
- Strong move (pole) followed by tight parallel channel pullback (flag)
- Flag should retrace 30-50% of the pole; deeper = weaker
- Breakout of flag in direction of pole = continuation
- Measured target: pole length added to breakout point

#### Ascending Triangle (Bullish)
- Flat resistance + rising support (higher lows)
- Buyers increasingly aggressive, sellers at fixed level
- Breakout above flat resistance = bullish
- Better in uptrend context

#### Descending Triangle (Bearish)
- Flat support + falling resistance (lower highs)
- Sellers increasingly aggressive, buyers at fixed level
- Breakdown below flat support = bearish
- Better in downtrend context

#### Rectangle
- Price oscillating between two horizontal levels
- Neutral until breakout
- Volume contraction inside, expansion on breakout = real

### Reversal Patterns

#### Head & Shoulders (Top)
- Three peaks: left shoulder, head (higher), right shoulder (lower)
- Neckline break = trend reversal
- Measured target: distance from head to neckline, projected down

#### Inverse Head & Shoulders (Bottom)
- Three troughs; middle (head) deepest
- Neckline break = bullish reversal

#### Double Top / Double Bottom
- Two tests of same level, second test fails
- Double top = resistance holding twice → sell on neckline break
- Double bottom = support holding twice → buy on neckline break

#### Cup & Handle
- Rounded bottom (cup) + small consolidation (handle)
- Breakout of handle = major bullish move
- Typically forms over weeks to months

## Pattern Quality Checklist
- [ ] Pattern is clean and symmetrical
- [ ] Duration appropriate for timeframe (weekly pattern = weeks to form)
- [ ] Volume pattern fits (contraction in base, expansion on breakout)
- [ ] HTF trend context supports pattern direction
- [ ] No broken pattern or false start

## Scoring Rubric (0–100)

| Condition | Points |
|---|---|
| Valid recognizable pattern present | 25 |
| Pattern on daily or higher timeframe | 20 |
| Context aligns (trend + zone + pattern agree) | 25 |
| Volume confirms pattern | 15 |
| Measured target has clear path (no obstacles) | 15 |

## Output Format
```json
{
  "agent": "chart_patterns",
  "symbol": "SYMBOL",
  "pattern": "flag|ascending_triangle|rectangle|h&s|double_bottom|...|none",
  "pattern_timeframe": "daily|weekly",
  "direction": "bullish|bearish|neutral",
  "completion_pct": 0-100,
  "breakout_level": 0.0,
  "measured_target": 0.0,
  "context_aligned": true,
  "score": 0-100,
  "notes": "..."
}
```
