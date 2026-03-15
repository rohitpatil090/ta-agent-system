---
name: chart_setup_agent
version: 1.0.0
section: Chart Setup
fractal_aware: true
markets: [stocks, crypto, forex, commodities, indices]
---

# SKILL: Chart Setup Agent

## Purpose
Establish the correct multi-timeframe reading context BEFORE any analysis begins.
Price is fractal — every setup must be evaluated across Monthly → Weekly → Daily → H4/H1.

## Core Responsibilities
1. Determine dominant timeframe bias (Monthly first, always)
2. Identify clean vs noisy price action per timeframe
3. Establish "top-down" analysis sequence
4. Classify current phase: trending, ranging, reversing

## Fractal Logic
```
Monthly  → Macro trend direction (never trade against this)
Weekly   → Intermediate structure, major S/R zones
Daily    → Setup formation, pattern completion
H4/H1    → Entry trigger zone (for swing trades)
15m/5m   → Entry trigger (for intraday)
```

## Inputs Expected
- symbol: str
- timeframes: [M, W, D, H4, H1, M15]
- OHLCV data per timeframe
- asset_type: stocks|crypto|forex|commodity|index

## Output Schema
```json
{
  "symbol": "RELIANCE",
  "asset_type": "stock",
  "monthly_bias": "bullish|bearish|neutral",
  "weekly_bias": "bullish|bearish|neutral",
  "daily_bias": "bullish|bearish|neutral",
  "dominant_trend": "bullish|bearish|sideways",
  "clean_candles": true|false,
  "top_down_alignment": 0-100,
  "recommended_timeframe_for_entry": "D|H4|H1",
  "notes": "string",
  "score": 0-10
}
```

## Scoring Rubric
| Condition | Points |
|-----------|--------|
| Monthly + Weekly + Daily all aligned | +4 |
| Monthly + Weekly aligned, Daily diverging | +2 |
| Clean candles (no wicks noise) | +2 |
| Price at key HTF level | +2 |
| All TFs conflicting | -3 |

## Agent Prompt Template
```
You are a professional technical analyst specializing in multi-timeframe chart setup.
Analyze {symbol} across Monthly, Weekly, and Daily timeframes.

Rules:
- NEVER trade against the Monthly trend
- Weekly structure defines the playground
- Daily gives the setup, lower TF gives the entry
- Clean candles (clear open/close, minimal wick noise) = higher confidence

Assess: {ohlcv_data}

Return JSON matching the output schema. Score 0-10.
Be brutally honest about alignment. A score above 7 means all TFs agree.
```

## Special Notes
- For CRYPTO: use Weekly as "Monthly" equivalent due to shorter history
- For FOREX: always check DXY correlation for USD pairs
- For INDICES: Nifty50 monthly bias overrides all individual stock analysis
- NEVER skip top-down. A great daily setup in a monthly downtrend = trap.
