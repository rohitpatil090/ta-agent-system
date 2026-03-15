# TA Agent System

> 12-agent technical analysis scanner — NSE, Crypto, Forex, Commodities, Indices
> All 3 orchestration modes: Sequential · Parallel · Hierarchical MTF
> Price is fractal. The same logic runs at every timeframe.

---

## Architecture

```
📂 ta-agent-system/
┃
┣ 📂 agents/                  ← 12 TA agents (each with SKILL.md)
┃ ┣ 01_chart_setup/
┃ ┣ 02_market_structure/      ← HH/HL/LH/LL fractal detection
┃ ┣ 03_trend_analysis/        ← EMA cascade, ADX, trendline
┃ ┣ 04_support_resistance/    ← Swing levels, zones, touches
┃ ┣ 05_demand_supply/         ← RBR/DBR/RBD/DBD institutional zones
┃ ┣ 06_candlestick/           ← Pattern detection in context
┃ ┣ 07_breakouts/             ← Real vs fake, retest entries
┃ ┣ 08_volume/                ← OBV, climax, dry pullback
┃ ┣ 09_chart_patterns/        ← Flags, triangles, H&S, etc.
┃ ┣ 10_mtf/                   ← Timeframe alignment judge
┃ ┣ 11_liquidity/             ← BSL/SSL, EQH/EQL, sweeps ← NEW
┃ ┗ 12_trade_planning/        ← Entry/SL/T1/T2 builder
┃
┣ 📂 orchestrator/
┃ ┗ master.py                 ← All 3 pipelines → final score
┃
┣ 📂 scanner/
┃ ┣ main.py                   ← FastAPI backend
┃ ┣ data_feed.py              ← yfinance + ccxt data
┃ ┗ watchlists/               ← NSE/Crypto/Forex/Commodities/Indices
┃
┣ 📂 tradingview/
┃ ┗ pine_scripts/             ← 4 Pine Script v5 indicators
┃   ┣ 01_structure_liquidity.pine
┃   ┣ 02_demand_supply_zones.pine
┃   ┣ 03_mtf_alignment_scanner.pine
┃   ┗ 04_volume_breakout.pine
┃
┣ 📂 dashboard/
┃ ┗ index.html                ← Dark terminal UI
┃
┗ 📂 config/
  ┣ markets.yaml              ← All market settings + weights
  ┗ settings.yaml             ← Global config
```

---

## Quick Start

```bash
# 1. Install
pip install -r requirements.txt

# 2. Run
./run.sh
# or: python scanner/main.py

# 3. Open dashboard
# http://localhost:8000/dashboard

# 4. Scan a market
curl http://localhost:8000/scan/nse
curl http://localhost:8000/scan/crypto
curl http://localhost:8000/analyze/RELIANCE.NS
```

---

## The 3-Pipeline Orchestrator

All three run on every symbol, then combine into one master score:

| Pipeline | Logic | Weight |
|---|---|---|
| Sequential | Chart setup → Structure → Trend → S/R → D/S → ... (early disqualification gates) | 20% |
| Parallel | All 11 agents run simultaneously, weighted average | 50% |
| Hierarchical | Monthly bias → Weekly → Daily → Intraday (fractal cascade) | 30% |

**Master Score = (Parallel×0.5) + (MTF Hierarchical×0.3) + (Sequential Gate×0.2)**

Minimum qualifying score: **65/100**

---

## Fractal Core Principle

> Price is fractal. The same structure, patterns and zones exist at every timeframe.

The system applies identical logic at Monthly → Weekly → Daily → 4H → 1H.
A signal that aligns across 3+ timeframes = highest probability trade.
Higher timeframe signals receive proportionally higher weights.

---

## TradingView Integration

See `tradingview/TRADINGVIEW_SETUP.md` for full walkthrough.

**Flow:**
1. Pine scripts run on your TradingView charts
2. When a signal fires → webhook to `POST /webhook/tradingview`
3. Backend runs full 12-agent analysis
4. Results appear on dashboard with trade plan

---

## Agent Weights (configurable in config/markets.yaml)

| Agent | Weight |
|---|---|
| Market Structure | 15% |
| MTF Alignment | 12% |
| Liquidity | 12% |
| Trend Analysis | 12% |
| Support/Resistance | 10% |
| Volume | 10% |
| Demand/Supply | 10% |
| Breakouts | 8% |
| Candlestick | 8% |
| Chart Patterns | 7% |
| Chart Setup | 5% |
| Trade Planning | Output only |

---

## Supported Markets

| Market | Provider | Symbols |
|---|---|---|
| NSE Stocks | yfinance (.NS) | Top 25 Nifty stocks |
| BSE Stocks | yfinance (.BO) | Top BSE stocks |
| Crypto | Binance via ccxt | BTC, ETH, SOL + 12 more |
| Forex | yfinance (=X) | Major + USDINR |
| Commodities | yfinance | Gold, Silver, Crude, Gas |
| Indices | yfinance (^) | Nifty, S&P500, Nasdaq, FTSE, N225 |
