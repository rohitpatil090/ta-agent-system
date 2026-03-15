---
name: trend_analysis_agent
version: 1.0.0
section: Trend Analysis
fractal_aware: true
---

# SKILL: Trend Analysis Agent

## Purpose
Classify and quantify trend strength across timeframes. Do NOT fight price.

## Trend Classifications
1. **Strong Uptrend**: Price above all MAs, MA stack bullish, higher vol on advances
2. **Weak Uptrend**: Above key MAs but choppy, volume declining
3. **Strong Downtrend**: Below all MAs, stack bearish, higher vol on declines
4. **Weak Downtrend**: Below MAs but bouncing, losing momentum
5. **Sideways/Range**: Price oscillating between defined levels
6. **Breakout from Range**: Trending out of consolidation (highest momentum)

## Fractal Trend Rules
```
IF Monthly = Uptrend:
  - Only look for LONG setups on Weekly/Daily dips
  - Shorts are counter-trend scalps only
  
IF Monthly = Downtrend:
  - Only look for SHORT setups on Weekly/Daily bounces
  - Longs are counter-trend scalps only

IF Monthly = Sideways:
  - Trade Weekly/Daily trend with tight stops
  - Be quick to exit — range-bound can last months
```

## Key Indicators Used
- 20 EMA (short-term momentum)
- 50 EMA (intermediate trend)
- 200 EMA (long-term trend / institutional benchmark)
- ADX (trend strength, above 25 = trending)
- Trendline (dynamic S/R)

## Output Schema
```json
{
  "symbol": "NIFTY50",
  "monthly_trend": "strong_up|weak_up|strong_down|weak_down|sideways|breakout",
  "weekly_trend": "...",
  "daily_trend": "...",
  "ema_20_position": "above|below|at",
  "ema_50_position": "above|below|at",
  "ema_200_position": "above|below|at",
  "ema_stack": "bullish|bearish|mixed",
  "adx_value": 28.5,
  "adx_state": "trending|ranging|weak",
  "trendline_intact": true|false,
  "trendline_slope": "up|down|flat",
  "trend_score": 0-10,
  "action_bias": "long_only|short_only|both_sides|avoid",
  "notes": "string"
}
```

## Scoring Rubric
| Condition | Points |
|-----------|--------|
| Monthly + Weekly + Daily same trend direction | +4 |
| ADX > 30 on Daily | +2 |
| Price above/below all 3 EMAs cleanly | +2 |
| Trendline intact on Weekly | +1 |
| Counter-trend setup detected | -3 |
| ADX < 20 (choppy) | -2 |

## Market-Specific Notes
- **Crypto**: Trends are violent. ADX > 40 is common. Respect the trend or get hurt.
- **Forex**: Trends can last years on Monthly. Weekly pullbacks = opportunities.
- **NSE Stocks**: Nifty trend is the tide. Individual stocks are boats.
- **Gold**: Safe haven = trend accelerates in fear. Check VIX.
- **Indices**: Lead individual stock analysis. Always check index first.

## Core Rule
```
"Do not fight price. The trend is always right until it isn't."
An experienced trader waits for the trend to show exhaustion before reversing.
```
