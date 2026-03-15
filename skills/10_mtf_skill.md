---
name: mtf_agent
version: 1.0.0
section: Multi-Timeframe Analysis
fractal_aware: true
---

# SKILL: Multi-Timeframe Agent

## Core Philosophy
"Alignment is power." When Monthly, Weekly, and Daily all point the same direction,
you have the highest-probability setup possible. One TF = opinion. Three TFs = conviction.

## Top-Down Cascade (The Law)
```
Step 1: MONTHLY  → What is the BIG picture? Bull? Bear? Range?
Step 2: WEEKLY   → Is the intermediate trend aligned? Where is price in the weekly range?
Step 3: DAILY    → What is the SETUP? Support/demand? Breakout? Pattern?
Step 4: H4/H1    → What is the ENTRY TRIGGER? Confirmation candle? Retest?
Step 5: M15/M5   → Fine-tune entry for precision (only for intraday)
```

## Alignment Scoring Matrix
```
Monthly | Weekly | Daily → Score
Bull    | Bull   | Bull  → 10/10 (max long bias)
Bull    | Bull   | Bear  →  7/10 (daily pullback in uptrend)
Bull    | Bear   | Bull  →  5/10 (weak — weekly correcting)
Bull    | Bear   | Bear  →  3/10 (only counter-trend longs)
Bear    | Bear   | Bear  → 10/10 (max short bias)
Bear    | Bear   | Bull  →  7/10 (daily bounce in downtrend)
Bear    | Bull   | Bull  →  4/10 (weekly dead cat bounce?)
Neutral | Any    | Any   →  5/10 (range trade only)
```

## Output Schema
```json
{
  "symbol": "USDINR",
  "monthly_direction": "bull|bear|neutral",
  "weekly_direction": "bull|bear|neutral",
  "daily_direction": "bull|bear|neutral",
  "h4_direction": "bull|bear|neutral",
  "alignment_score": 8,
  "max_timeframe_alignment": "monthly_weekly_daily",
  "entry_timeframe": "H4",
  "trigger_timeframe": "H1",
  "trade_type": "swing|position|intraday",
  "htf_bias": "long_only|short_only|both|avoid",
  "ltf_trigger_ready": true|false,
  "mtf_score": 0-10,
  "notes": "string"
}
```

## Scoring
| Condition | Points |
|-----------|--------|
| All 3 HTFs aligned (M+W+D) | +5 |
| Monthly + Weekly aligned | +3 |
| Daily confirming HTF direction | +2 |
| H4 trigger in direction | +1 |
| Daily counter to weekly | -2 |
| All TFs conflicting | -4 |

## Maxim
```
"Alignment is power. The more timeframes agree, the less risk you take.
Trade WITH the fractal, never against it."
```
