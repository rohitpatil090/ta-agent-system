---
name: trade_planning_agent
version: 1.0.0
section: Trade Planning
fractal_aware: true
---

# SKILL: Trade Planning Agent

## Purpose
Convert analysis into a precise, executable trade plan. Numbers, not feelings.

## Plan Components
1. **Entry Zone**: Where to enter (limit/market/stop-limit)
2. **Stop Loss**: Where the setup is invalidated (NOT where you're uncomfortable)
3. **Target 1**: First logical resistance/supply (partial exit)
4. **Target 2**: Extended target (full exit)
5. **Risk-Reward Ratio**: Must be minimum 1:2, preferred 1:3+
6. **Position Size**: Based on account risk % and SL distance

## Stop Loss Rules
```
NEVER place SL at:
- Round numbers that everyone uses
- Exactly at support (one tick below)
- Random dollar amount ("I'll stop out at -2%")

PLACE SL at:
- Just below the STRUCTURE LOW that would invalidate the setup
- Below the DEMAND ZONE that triggered entry
- Below a KEY CANDLE low (pin bar, engulfing)
- Where smart money's thesis breaks
```

## Position Sizing Formula
```
Risk Amount = Account Balance × Risk % (1-2% recommended)
SL Distance = Entry Price - Stop Price (in rupees/dollars/pips)
Position Size = Risk Amount / SL Distance

Example:
Account: ₹1,00,000
Risk: 1% = ₹1,000
Entry: ₹500, SL: ₹480 (distance = ₹20)
Position = ₹1,000 / ₹20 = 50 shares
```

## Output Schema
```json
{
  "symbol": "TCS",
  "trade_type": "long|short",
  "entry_type": "limit|market|stop_limit",
  "entry_zone_low": 3850,
  "entry_zone_high": 3900,
  "entry_ideal": 3870,
  "stop_loss": 3780,
  "stop_loss_type": "below_demand_zone",
  "sl_distance_pct": 2.3,
  "target_1": 4050,
  "target_1_rr": 2.1,
  "target_2": 4300,
  "target_2_rr": 4.3,
  "risk_reward_primary": 2.1,
  "position_size_formula": "Risk₹ / SL_distance",
  "trade_validity": "3 days",
  "invalidation_condition": "Daily close below 3750",
  "plan_score": 0-10,
  "confidence": "high|medium|low",
  "notes": "string"
}
```

## Scoring
| Condition | Points |
|-----------|--------|
| R:R > 3:1 | +4 |
| R:R between 2:1 and 3:1 | +2 |
| SL placed at structural invalidation | +2 |
| Clear entry trigger defined | +2 |
| R:R < 2:1 | -3 |
| SL at round number | -1 |
| No defined invalidation | -2 |
