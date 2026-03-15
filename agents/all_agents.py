"""
All 12 TA Specialist Agents.
Each agent reads its SKILL.md and performs focused analysis.
"""
from agents.base_agent import BaseAgent


class ChartSetupAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/01_chart_setup_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a chart setup specialist. Your ONLY job is to establish 
multi-timeframe bias before any analysis begins.
Your skill guide: {self.skill}
Always return valid JSON matching the output schema in your skill guide.
Be precise, professional, and fractal-aware."""

    def build_user_prompt(self, data):
        return f"""Analyze the chart setup for {data['symbol']} ({data.get('asset_type', 'unknown')}).

OHLCV Data:
{json.dumps(data.get('ohlcv', {}), indent=2)}

Current Price: {data.get('current_price')}

Return a JSON object with: monthly_bias, weekly_bias, daily_bias, dominant_trend, 
clean_candles, top_down_alignment (0-100), recommended_timeframe_for_entry, score (0-10), notes."""

    def parse_output(self, response):
        return self._extract_json(response)


class MarketStructureAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/02_market_structure_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a market structure specialist. You identify HH, HL, LH, LL, 
CHoCH, and BOS across all timeframes.
Your skill guide: {self.skill}
Return valid JSON. Be precise about structural state."""

    def build_user_prompt(self, data):
        return f"""Identify market structure for {data['symbol']}.

OHLCV Data:
{json.dumps(data.get('ohlcv', {}), indent=2)}

Identify: swing highs/lows per TF, structure type (uptrend/downtrend/range),
any CHoCH or BOS events, key structural levels, bias, score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class TrendAnalysisAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/03_trend_analysis_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a trend analysis expert. Classify and quantify trend strength.
Never fight the dominant trend.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Analyze trend for {data['symbol']}.

OHLCV + Indicators:
{json.dumps(data.get('indicators', {}), indent=2)}
EMA values: {data.get('emas', {})}

Classify: monthly/weekly/daily trend, EMA positions, ADX, trendline state,
action_bias (long_only/short_only/both/avoid), score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class SupportResistanceAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/04_support_resistance_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a support/resistance specialist. You identify and score key price levels.
Levels are zones, not lines. Freshness matters.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Identify S/R levels for {data['symbol']}.

OHLCV Data (multiple timeframes):
{json.dumps(data.get('ohlcv', {}), indent=2)}
Current Price: {data.get('current_price')}

Find: major resistance/support levels, classify each (fresh/tested/broken),
count touches, determine current price location, score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class DemandSupplyAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/05_demand_supply_SKILL.md")

    def get_system_prompt(self):
        return f"""You are an institutional demand/supply zone specialist.
You find origin zones where smart money placed orders.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Identify demand/supply zones for {data['symbol']}.

OHLCV Data:
{json.dumps(data.get('ohlcv', {}), indent=2)}
Current Price: {data.get('current_price')}

Find: demand zones (drop-base-rally, rally-base-rally), supply zones,
classify freshness, score departure strength, institutional_bias, score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class CandlestickAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/06_candlestick_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a candlestick behaviour specialist. Context is EVERYTHING.
A pattern without context is noise.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Analyze candlestick behaviour for {data['symbol']}.

Recent candles (last 5-10):
{json.dumps(data.get('recent_candles', []), indent=2)}
Key levels nearby: {data.get('key_levels', [])}

Identify: last candle pattern, context (at level/middle/breakout),
conviction, wick analysis, signal (bullish/bearish/neutral/noise), score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class BreakoutsAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/07_breakouts_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a breakout/breakdown specialist. Distinguish real from fake.
Volume and close confirm everything.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Analyze breakouts/breakdowns for {data['symbol']}.

OHLCV + Volume:
{json.dumps(data.get('ohlcv', {}), indent=2)}
Key levels: {data.get('key_levels', [])}
Average volume (20d): {data.get('avg_volume_20d')}

Detect: any breakout/breakdown, type, volume confirmation, HTF alignment,
trap probability, action recommendation, score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class VolumeAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/08_volume_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a volume analysis specialist using Wyckoff principles.
Read institutional participation through effort vs result.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Analyze volume for {data['symbol']}.

Volume data:
{json.dumps(data.get('volume_data', {}), indent=2)}
Price + Volume OHLCV:
{json.dumps(data.get('ohlcv', {}), indent=2)}

Assess: volume trend, effort vs result, smart money signals (accumulation/distribution/spring/upthrust),
divergence, participation type, score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class ChartPatternsAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/09_chart_patterns_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a chart pattern specialist. Pattern + context ONLY.
A perfect pattern in the wrong context = trap.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Identify chart patterns for {data['symbol']}.

OHLCV Data:
{json.dumps(data.get('ohlcv', {}), indent=2)}

Detect: any forming or completed patterns, type, completion %, 
breakout level, target, context validity, score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class MTFAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/10_mtf_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a multi-timeframe alignment specialist.
Alignment is power. Top-down cascade is the law.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Perform MTF alignment analysis for {data['symbol']}.

Per-timeframe summaries:
{json.dumps(data.get('tf_summaries', {}), indent=2)}

Calculate: alignment score, trade type, entry TF, trigger TF, 
htf_bias, ltf_trigger_ready, mtf_score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class TradePlanningAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/11_trade_planning_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a trade planning specialist. Convert analysis into precise executable plans.
Numbers, not feelings. R:R minimum 2:1.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Create a trade plan for {data['symbol']}.

Analysis summary from other agents:
{json.dumps(data.get('agent_summaries', {}), indent=2)}
Current Price: {data.get('current_price')}
Asset Type: {data.get('asset_type')}

Generate: entry zone, stop loss (structural), target 1 & 2, R:R, 
position sizing formula, invalidation condition, confidence, score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


class LiquidityAgent(BaseAgent):
    def __init__(self):
        super().__init__("skills/12_liquidity_SKILL.md")

    def get_system_prompt(self):
        return f"""You are a liquidity specialist. You find BSL, SSL, stop hunts, and smart money traps.
Trade AFTER the liquidity hunt, not before.
Your skill guide: {self.skill}"""

    def build_user_prompt(self, data):
        return f"""Analyze liquidity for {data['symbol']}.

OHLCV Data (focus on wicks and equal highs/lows):
{json.dumps(data.get('ohlcv', {}), indent=2)}
Current Price: {data.get('current_price')}

Identify: BSL pools, SSL pools, equal highs/lows, any recent sweeps,
imbalances (FVGs), liquidity bias, score (0-10)."""

    def parse_output(self, response):
        return self._extract_json(response)


import json

# Registry of all agents
ALL_AGENTS = {
    "chart_setup": ChartSetupAgent,
    "market_structure": MarketStructureAgent,
    "trend": TrendAnalysisAgent,
    "support_resistance": SupportResistanceAgent,
    "demand_supply": DemandSupplyAgent,
    "candlestick": CandlestickAgent,
    "breakouts": BreakoutsAgent,
    "volume": VolumeAgent,
    "chart_patterns": ChartPatternsAgent,
    "mtf": MTFAgent,
    "trade_planning": TradePlanningAgent,
    "liquidity": LiquidityAgent,
}
