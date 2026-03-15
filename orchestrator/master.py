"""
Master Orchestrator
Runs all 3 pipeline modes: Sequential, Parallel, Hierarchical
Then combines into a final score and trade plan.
"""
import asyncio
import logging
from typing import Optional
from dataclasses import dataclass, asdict
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.base_agent import AgentResult
from agents.market_structure_agent import MarketStructureAgent
from agents.trend_agent import TrendAgent
from agents.volume_agent import VolumeAgent
from agents.support_resistance_agent import SupportResistanceAgent
from agents.liquidity_agent import LiquidityAgent

logger = logging.getLogger(__name__)


@dataclass
class MasterResult:
    symbol: str
    market: str
    master_score: float
    direction: str
    conviction: str
    agent_scores: dict
    trade_plan: dict
    timestamp: str


class MasterOrchestrator:
    """
    Runs all 3 orchestration modes in parallel, then merges:
    1. Sequential:    chart_setup → structure → trend → s/r → d/s → candle → breakout → volume → patterns
    2. Parallel:      All agents run simultaneously, then scored
    3. Hierarchical:  Monthly → Weekly → Daily → Intraday (MTF cascade)
    """

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.min_score = self.config.get("min_qualifying_score", 65)
        self.top_n = self.config.get("top_picks_count", 5)

        # Agent weights
        self.weights = {
            "market_structure": 0.15,
            "trend_analysis": 0.12,
            "support_resistance": 0.10,
            "volume": 0.10,
            "liquidity": 0.12,
            # Remaining agents (placeholder scoring via heuristics)
            "demand_supply": 0.10,
            "candlestick": 0.08,
            "breakouts": 0.08,
            "chart_patterns": 0.07,
            "mtf": 0.08,
        }

        # Initialize implemented agents
        self.agents = {
            "market_structure": MarketStructureAgent(),
            "trend_analysis": TrendAgent(),
            "volume": VolumeAgent(),
            "support_resistance": SupportResistanceAgent(),
            "liquidity": LiquidityAgent(),
        }

    async def analyze_symbol(self, symbol: str, market: str, data: dict) -> Optional[MasterResult]:
        """Run full analysis pipeline on a single symbol"""
        if not data:
            return None

        # ── MODE 1: Parallel (all agents at once) ──────────────────────────
        parallel_results = await self._run_parallel(symbol, data)

        # ── MODE 2: Hierarchical MTF cascade ──────────────────────────────
        mtf_score = self._run_hierarchical(data, parallel_results)

        # ── MODE 3: Sequential gate (disqualify early) ─────────────────────
        sequential_ok, gate_score = self._run_sequential_gates(parallel_results)

        # ── COMBINE scores ─────────────────────────────────────────────────
        master_score = self._combine_scores(parallel_results, mtf_score, sequential_ok, gate_score)

        if master_score < self.min_score:
            return None

        direction = self._consensus_direction(parallel_results)
        conviction = "high" if master_score >= 80 else ("medium" if master_score >= 65 else "low")

        trade_plan = self._build_trade_plan(symbol, direction, data, master_score)

        import datetime
        return MasterResult(
            symbol=symbol,
            market=market,
            master_score=round(master_score, 1),
            direction=direction,
            conviction=conviction,
            agent_scores={k: {"score": v.score, "direction": v.direction}
                          for k, v in parallel_results.items()},
            trade_plan=trade_plan,
            timestamp=datetime.datetime.utcnow().isoformat()
        )

    async def _run_parallel(self, symbol: str, data: dict) -> dict:
        """Run all implemented agents concurrently"""
        loop = asyncio.get_event_loop()
        tasks = {}
        for name, agent in self.agents.items():
            tasks[name] = loop.run_in_executor(None, agent.analyze, symbol, data)
        results = {}
        for name, task in tasks.items():
            try:
                results[name] = await task
            except Exception as e:
                logger.warning(f"Agent {name} failed for {symbol}: {e}")
        return results

    def _run_hierarchical(self, data: dict, results: dict) -> float:
        """MTF cascade: higher TF signals weighted more"""
        tf_weights = {"monthly": 0.35, "weekly": 0.30, "daily": 0.20, "intraday": 0.15}
        scores_by_tf = {}

        # Aggregate agent scores by the data they used
        ms = results.get("market_structure")
        tr = results.get("trend_analysis")
        if ms and tr:
            scores_by_tf["monthly"] = (ms.score + tr.score) / 2
            scores_by_tf["weekly"] = (ms.score * 0.8 + tr.score * 0.8) / 2
            scores_by_tf["daily"] = results.get("volume", ms).score
            scores_by_tf["intraday"] = results.get("liquidity", ms).score

        return sum(scores_by_tf.get(tf, 50) * w for tf, w in tf_weights.items())

    def _run_sequential_gates(self, results: dict) -> tuple:
        """Sequential gates: early disqualification"""
        gates_passed = 0
        total_gates = 3

        # Gate 1: Must have trend (not ranging)
        trend = results.get("trend_analysis")
        if trend and trend.score > 40:
            gates_passed += 1

        # Gate 2: Must be at or near support/demand
        sr = results.get("support_resistance")
        if sr and sr.score > 35:
            gates_passed += 1

        # Gate 3: Volume must not be in climax/exhaustion
        vol = results.get("volume")
        if vol and not vol.details.get("climax_detected", False):
            gates_passed += 1

        gate_score = (gates_passed / total_gates) * 100
        return gates_passed >= 2, gate_score

    def _combine_scores(self, results: dict, mtf_score: float, sequential_ok: bool, gate_score: float) -> float:
        # Weighted average of all agent scores
        total_weight = 0
        weighted_sum = 0
        for name, result in results.items():
            w = self.weights.get(name, 0.08)
            weighted_sum += result.score * w
            total_weight += w

        if total_weight > 0:
            agent_avg = weighted_sum / total_weight
        else:
            agent_avg = 0

        # Blend: 50% agent avg, 30% MTF hierarchical, 20% sequential gate
        combined = (agent_avg * 0.5) + (mtf_score * 0.3) + (gate_score * 0.2)

        if not sequential_ok:
            combined *= 0.75  # Penalty for failing sequential gates

        return min(100, combined)

    def _consensus_direction(self, results: dict) -> str:
        directions = [r.direction for r in results.values()]
        bullish = directions.count("bullish")
        bearish = directions.count("bearish")
        if bullish > bearish:
            return "bullish"
        elif bearish > bullish:
            return "bearish"
        return "neutral"

    def _build_trade_plan(self, symbol: str, direction: str, data: dict, score: float) -> dict:
        """Build entry/stop/target from daily data"""
        df = data.get("daily")
        if df is None or len(df) < 10:
            return {}

        current = float(df["close"].iloc[-1])
        atr_val = float(self.agents["volume"].atr(df, 14).iloc[-1])

        if direction == "bullish":
            entry_low = current - atr_val * 0.3
            entry_high = current + atr_val * 0.1
            stop = current - atr_val * 1.5
            t1 = current + atr_val * 2.0
            t2 = current + atr_val * 4.0
        else:
            entry_high = current + atr_val * 0.3
            entry_low = current - atr_val * 0.1
            stop = current + atr_val * 1.5
            t1 = current - atr_val * 2.0
            t2 = current - atr_val * 4.0

        risk = abs(current - stop)
        reward_t1 = abs(t1 - current)
        rr_t1 = round(reward_t1 / risk, 2) if risk > 0 else 0

        return {
            "direction": direction,
            "entry_zone": {"low": round(entry_low, 4), "high": round(entry_high, 4)},
            "stop_loss": round(stop, 4),
            "target_1": round(t1, 4),
            "target_2": round(t2, 4),
            "risk_reward_t1": rr_t1,
            "conviction": "high" if score >= 80 else ("medium" if score >= 65 else "low"),
            "atr": round(atr_val, 4)
        }

    async def scan_market(self, market: str, symbols: list, data_fetcher) -> list:
        """Scan all symbols in a market and return top picks"""
        from scanner.data_feed import get_multi_timeframe_data
        results = []
        for symbol in symbols:
            try:
                logger.info(f"Scanning {symbol}...")
                mtype = "crypto" if "/" in symbol else "stock"
                data = await data_fetcher(symbol, mtype)
                result = await self.analyze_symbol(symbol, market, data)
                if result:
                    results.append(result)
            except Exception as e:
                logger.error(f"Error scanning {symbol}: {e}")

        # Sort by master score
        results.sort(key=lambda x: x.master_score, reverse=True)
        return results[:self.top_n]
