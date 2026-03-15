---
name: volume_agent
version: 1.0.0
section: Volume Analysis
fractal_aware: true
---

# SKILL: Volume Analysis Agent

## Purpose
Volume is the fuel. Price without volume = opinion. Price WITH volume = conviction.
Read institutional participation through effort vs result analysis.

## Volume Concepts
1. **Breakout Volume**: Surge on breakout = real move. Dry = trap.
2. **Dry Pullback Volume**: Price pulls back on low volume = healthy. Buyers not selling.
3. **Climax Volume**: Exhaustion spike — massive volume, little price progress = reversal signal
4. **Weak Participation**: Price rising but volume declining = distribution beginning
5. **Volume Divergence**: Price makes new high, volume makes new LOW → bearish divergence

## Effort vs Result (Wyckoff Principle)
```
Large effort (volume) + Large result (price move) = NORMAL (trend is real)
Large effort (volume) + Small result (small move) = ABSORPTION (reversal coming)
Small effort (volume) + Large result (price move) = EASE OF MOVEMENT (path of least resistance)
Small effort (volume) + Small result (small move) = DISINTEREST (stay out)
```

## Smart Money Volume Signals
- **Accumulation**: Repeated tests of support on DECLINING volume = SM buying quietly
- **Distribution**: Repeated tests of resistance on DECLINING volume = SM selling quietly
- **Spring**: Price dips below support on HIGH volume but CLOSES above = SM absorbed sell orders
- **Upthrust**: Price spikes above resistance on HIGH volume but CLOSES below = SM absorbing buys

## Output Schema
```json
{
  "symbol": "CRUDEOIL",
  "volume_trend": "increasing|decreasing|neutral",
  "volume_vs_20ma": 1.8,
  "breakout_volume_confirmed": true|false,
  "pullback_volume_dry": true|false,
  "climax_volume_detected": false,
  "volume_divergence": {
    "detected": true,
    "type": "bullish|bearish",
    "description": "Price new high, volume lower high = distribution"
  },
  "effort_vs_result": "normal|absorption|ease_of_movement|disinterest",
  "smart_money_signal": "accumulation|distribution|spring|upthrust|none",
  "volume_score": 0-10,
  "participation": "institutional|retail|mixed|absent",
  "notes": "string"
}
```

## Scoring
| Condition | Points |
|-----------|--------|
| Breakout + volume > 2x avg | +3 |
| Pullback on dry volume (healthy) | +3 |
| Wyckoff spring/upthrust detected | +3 |
| Accumulation pattern visible | +2 |
| Volume divergence (bearish on highs) | -3 |
| Climax volume at key level | +1 (but watch for reversal) |
| No volume data available | 0 (no score) |

## Asset-Specific Notes
- **Crypto**: Volume data is noisy (wash trading). Use OI (open interest) as supplement.
- **NSE Stocks**: Delivery % is crucial. High delivery = genuine interest.
- **Forex**: No centralized volume. Use tick volume as proxy.
- **Commodities**: Watch rollover days — volume spikes may be technical.
