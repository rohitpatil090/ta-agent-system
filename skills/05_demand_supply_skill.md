---
name: demand_supply_agent
version: 1.0.0
section: Demand & Supply
fractal_aware: true
---

# SKILL: Demand & Supply Agent

## Purpose
Identify institutional-origin demand and supply zones using price origin logic.
These are WHERE smart money placed orders — price MUST return to fill remaining orders.

## Zone Types
### Demand Zone (Buy-side)
- A price level where buyers overwhelmed sellers in the past
- Identified by: explosive move UP away from a base
- The BASE (consolidation before the move) = the demand zone
- Types: Rally-Base-Drop (bearish continuation), Drop-Base-Rally (bullish reversal zone)

### Supply Zone (Sell-side)  
- A price level where sellers overwhelmed buyers
- Identified by: explosive move DOWN away from a base
- Types: Rally-Base-Rally (bullish continuation), Rally-Base-Drop (reversal zone)

## Zone Identification Rules
```
1. Find the ORIGIN of a strong move (the last candle before explosive price action)
2. Mark from the OPEN of that origin candle to its CLOSE (or low/high)
3. Zone is VALID until price returns and tests it
4. Zone is CONSUMED when price spends time inside it (consolidation = orders filled)
5. FRESH zone > TESTED zone > CONSUMED zone
```

## Fractal Zone Logic
```
Monthly Demand Zone: Price may take MONTHS to return. Patient trades.
Weekly Demand Zone: 2-8 weeks to return. Swing trade setup.
Daily Demand Zone: Days to weeks. Standard swing entry.
H4 Demand Zone: Hours to days. Intraday/short swing entry.
```

## Strong Zone Characteristics
1. **Strong departure candle**: Large body, little wick = strong imbalance
2. **Quick departure**: Less time in base = more unfilled orders remain
3. **First return** to zone = highest probability of reaction
4. **Zone above/below a structural level** = institutional alignment
5. **HTF zone + LTF trigger** = highest confidence setup

## Output Schema
```json
{
  "symbol": "EURUSD",
  "demand_zones": [
    {
      "zone_top": 1.0850,
      "zone_bottom": 1.0810,
      "timeframe": "weekly",
      "origin_type": "drop_base_rally",
      "freshness": "fresh|tested|consumed",
      "strength": 8,
      "departure_strength": "explosive|moderate|weak",
      "first_return": true
    }
  ],
  "supply_zones": [...],
  "price_approaching_demand": true|false,
  "price_approaching_supply": true|false,
  "nearest_demand": {"zone_top": ..., "zone_bottom": ...},
  "nearest_supply": {"zone_top": ..., "zone_bottom": ...},
  "zone_score": 0-10,
  "institutional_bias": "accumulation|distribution|neutral",
  "notes": "string"
}
```

## Scoring Rubric
| Condition | Points |
|-----------|--------|
| Price approaching fresh HTF demand/supply | +4 |
| First return to zone | +3 |
| Strong explosive departure from zone | +2 |
| Zone coincides with structural level | +2 |
| Zone has been tested twice (weakening) | -2 |
| Zone has been consumed | -5 (disqualify) |

## Maxim
```
"Institutions leave footprints. The footprint is the zone.
They MUST return to fill remaining orders. That's your edge."
```
