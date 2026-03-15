"""
Master Orchestrator
Coordinates all 3 pipeline styles and produces the final ranked output.
"""

import asyncio
import json
import time
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.base_agent import AgentResult
from agents.01_chart_setup.agent import ChartSetupAgent
from agents.02_market_structure.agent import MarketStructureAgent
from agents.12_liquidity.agent import LiquidityAgent


# ── Agent Registry ─────────────────────────────────────────────────────────────

AGENT_REGISTRY = {
    "chart_setup":      (ChartSetupAgent,     0.8),
    "market_structure": (MarketStructureAgent, 1.2),
    "trend_analysis":   (None,                 1.0),
    "support_resistance":(None,                1.0),
    "demand_supply":    (None,                 1.3),
    "candlestick":      (None,                 1.0),
    "breakouts":        (None,                 1.1),
    "volume":           (None,                 1.1),
    "chart_patterns":   (None,                 0.9),
    "multi_timeframe":  (None,                 1.4),
    "trade_planning":   (None,                 1.2),
    "liquidity":        (LiquidityAgent,       1.3),
}

# Weights used in final composite score
AGENT_WEIGHTS = {k: v[1] for k, v in AGENT_REGISTRY.items()}

TOTAL_WEIGHT = sum(AGENT_WEIGHTS.values())


# ── Pipeline 1: Sequential ─────────────────────────────────────────────────────

class SequentialPipeline:
    """
    Agents run in order. Each agent can use previous agent outputs.
    Gate: If chart_setup score < 40, skip the symbol entirely.
    If market_structure conflicts across TFs, skip lower-quality agents.
    """

    PIPELINE_ORDER = [
        "chart_setup", "market_structure", "trend_analysis",
        "support_resistance", "demand_supply", "candlestick",
        "breakouts", "volume", "chart_patterns",
        "multi_timeframe", "liquidity", "trade_planning"
    ]

    def run(self, symbol: str, market: str, data: dict) -> dict:
        results = {}
        context = {}  # Accumulates outputs for downstream agents

        for agent_name in self.PIPELINE_ORDER:
            AgentClass, _ = AGENT_REGISTRY.get(agent_name, (None, 1.0))

            # Early exit gate
            if agent_name == "market_structure" and "chart_setup" in results:
                if results["chart_setup"].score < 40:
                    return {"skipped": True, "reason": "Chart too choppy (score < 40)", "results": results}

            if AgentClass is not None:
                agent = AgentClass()
                enriched_data = {**data, "context": context}
                result = agent.safe_analyze(symbol, market, enriched_data)
                results[agent_name] = result
                context[agent_name] = result.to_dict()
            else:
                # Placeholder for agents not yet fully implemented
                results[agent_name] = _placeholder_result(agent_name, symbol, market)

        return {"skipped": False, "results": results, "pipeline": "sequential"}


# ── Pipeline 2: Parallel Scanner ───────────────────────────────────────────────

class ParallelScanner:
    """
    All agents run simultaneously.
    Final scoring agent aggregates results.
    Best for bulk scanning of many symbols quickly.
    """

    PARALLEL_GROUPS = {
        "group_a": ["chart_setup", "market_structure", "trend_analysis"],
        "group_b": ["support_resistance", "demand_supply", "liquidity"],
        "group_c": ["candlestick", "breakouts", "volume"],
        "group_d": ["chart_patterns", "multi_timeframe"],
        "group_e": ["trade_planning"],
    }

    def run(self, symbol: str, market: str, data: dict) -> dict:
        results = {}
        for group, agents in self.PARALLEL_GROUPS.items():
            for agent_name in agents:
                AgentClass, _ = AGENT_REGISTRY.get(agent_name, (None, 1.0))
                if AgentClass is not None:
                    results[agent_name] = AgentClass().safe_analyze(symbol, market, data)
                else:
                    results[agent_name] = _placeholder_result(agent_name, symbol, market)
        return {"skipped": False, "results": results, "pipeline": "parallel"}


# ── Pipeline 3: Hierarchical ────────────────────────────────────────────────────

class HierarchicalEngine:
    """
    MTF → Structure → Entry hierarchy.
    Only proceeds to next level if current level passes.
    Most selective, highest quality setups.
    """

    LEVELS = {
        "level_1_mtf":       ["chart_setup", "market_structure", "multi_timeframe"],
        "level_2_structure": ["trend_analysis", "support_resistance", "demand_supply", "liquidity"],
        "level_3_entry":     ["candlestick", "breakouts", "volume", "chart_patterns"],
        "level_4_plan":      ["trade_planning"],
    }

    LEVEL_THRESHOLDS = {
        "level_1_mtf": 60,
        "level_2_structure": 55,
        "level_3_entry": 50,
        "level_4_plan": 0,
    }

    def run(self, symbol: str, market: str, data: dict) -> dict:
        all_results = {}
        reached_level = None

        for level_name, agents in self.LEVELS.items():
            level_results = {}
            for agent_name in agents:
                AgentClass, _ = AGENT_REGISTRY.get(agent_name, (None, 1.0))
                if AgentClass is not None:
                    level_results[agent_name] = AgentClass().safe_analyze(symbol, market, data)
                else:
                    level_results[agent_name] = _placeholder_result(agent_name, symbol, market)

            level_avg = sum(r.score for r in level_results.values()) / len(level_results)
            all_results.update(level_results)
            reached_level = level_name

            threshold = self.LEVEL_THRESHOLDS[level_name]
            if level_avg < threshold:
                return {
                    "skipped": False,
                    "stopped_at": level_name,
                    "level_score": level_avg,
                    "reason": f"Level score {level_avg:.1f} < threshold {threshold}",
                    "results": all_results,
                    "pipeline": "hierarchical"
                }

        return {"skipped": False, "results": all_results, "pipeline": "hierarchical", "passed_all_levels": True}


# ── Master Orchestrator ─────────────────────────────────────────────────────────

class MasterOrchestrator:
    """
    Combines all 3 pipelines with intelligent selection.
    Produces composite score, final ranked list, and trade setups.
    """

    def __init__(self, mode: str = "hierarchical"):
        """
        mode: 'sequential' | 'parallel' | 'hierarchical' | 'all'
        """
        self.mode = mode
        self.sequential  = SequentialPipeline()
        self.parallel    = ParallelScanner()
        self.hierarchical = HierarchicalEngine()

    def analyze_symbol(self, symbol: str, market: str, data: dict) -> dict:
        """Run analysis on a single symbol using configured pipeline."""
        if self.mode == "sequential":
            output = self.sequential.run(symbol, market, data)
        elif self.mode == "parallel":
            output = self.parallel.run(symbol, market, data)
        elif self.mode == "hierarchical":
            output = self.hierarchical.run(symbol, market, data)
        else:  # "all" — run all and merge
            seq = self.sequential.run(symbol, market, data)
            par = self.parallel.run(symbol, market, data)
            hie = self.hierarchical.run(symbol, market, data)
            # Merge: hierarchical result takes priority, others fill gaps
            merged = {}
            for r in [seq, par, hie]:
                merged.update(r.get("results", {}))
            output = {"results": merged, "pipeline": "all", "skipped": False}

        if output.get("skipped"):
            return {"symbol": symbol, "market": market, "status": "SKIPPED", "reason": output.get("reason")}

        return self._compute_final_score(symbol, market, output)

    def scan_market(self, symbols: list, market: str, data_fn) -> list:
        """
        Scan a list of symbols and rank them.
        data_fn(symbol) should return the OHLCV data dict for that symbol.
        """
        scored = []
        for symbol in symbols:
            data = data_fn(symbol)
            result = self.analyze_symbol(symbol, market, data)
            if result.get("status") != "SKIPPED":
                scored.append(result)

        return sorted(scored, key=lambda x: x.get("composite_score", 0), reverse=True)

    def _compute_final_score(self, symbol: str, market: str, pipeline_output: dict) -> dict:
        results: dict = pipeline_output.get("results", {})
        if not results:
            return {"symbol": symbol, "market": market, "composite_score": 0, "status": "NO_DATA"}

        weighted_score = 0
        total_w = 0
        bias_votes = {"BULLISH": 0, "BEARISH": 0, "NEUTRAL": 0}
        agent_summaries = {}

        for agent_name, result in results.items():
            if isinstance(result, AgentResult):
                w = AGENT_WEIGHTS.get(agent_name, 1.0)
                weighted_score += result.score * w
                total_w += w
                bias_votes[result.bias] = bias_votes.get(result.bias, 0) + w
                agent_summaries[agent_name] = {
                    "score": result.score,
                    "bias": result.bias,
                    "confidence": result.confidence,
                    "notes": result.notes,
                }

        composite = (weighted_score / total_w) if total_w > 0 else 0

        # Dominant bias
        dominant_bias = max(bias_votes, key=bias_votes.get)

        # Grade
        if composite >= 85: grade = "A+"
        elif composite >= 75: grade = "A"
        elif composite >= 65: grade = "B"
        elif composite >= 55: grade = "C"
        else: grade = "D"

        # Actionability
        trade_result = results.get("trade_planning")
        trade_plan = trade_result.signals if isinstance(trade_result, AgentResult) else {}

        return {
            "symbol": symbol,
            "market": market,
            "composite_score": round(composite, 2),
            "grade": grade,
            "dominant_bias": dominant_bias,
            "bias_confidence": f"{bias_votes[dominant_bias]/total_w*100:.0f}%" if total_w > 0 else "N/A",
            "pipeline": pipeline_output.get("pipeline"),
            "agent_summaries": agent_summaries,
            "trade_plan": trade_plan,
            "status": "ANALYSED",
            "timestamp": time.time(),
        }

    def top_picks(self, scan_results: list, n: int = 10, min_score: float = 65.0) -> list:
        """Return top N picks above minimum composite score."""
        filtered = [r for r in scan_results if r.get("composite_score", 0) >= min_score]
        return filtered[:n]


def _placeholder_result(agent_name, symbol, market):
    return AgentResult(
        agent_name=agent_name, symbol=symbol, market=market,
        score=60, bias="NEUTRAL", confidence="LOW",
        signals={}, notes="Full implementation via Claude API + SKILL.md"
    )


if __name__ == "__main__":
    # Demo usage
    demo_data = {
        "candles": {
            "monthly": [{"open": 100+i, "high": 115+i, "low": 98+i, "close": 112+i, "volume": 1000000+i*50000} for i in range(12)],
            "weekly":  [{"open": 110+i, "high": 118+i, "low": 108+i, "close": 116+i, "volume": 500000+i*20000} for i in range(20)],
            "daily":   [{"open": 114+i*0.5, "high": 117+i*0.5, "low": 113+i*0.5, "close": 116+i*0.5, "volume": 150000+i*5000} for i in range(50)],
            "h4":      [{"open": 115+i*0.2, "high": 116+i*0.2, "low": 114+i*0.2, "close": 115.8+i*0.2, "volume": 40000+i*1000} for i in range(60)],
        }
    }

    orch = MasterOrchestrator(mode="hierarchical")
    result = orch.analyze_symbol("DEMO_STOCK", "NSE", demo_data)
    print(json.dumps(result, indent=2, default=str))
