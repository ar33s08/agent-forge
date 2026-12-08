"""Live demo: run a real agent against Qwen on DGX Spark via AgentForge.

Task originates on this MacBook, inference runs on the Spark, AgentForge executes
the tool, and every measurement (latency, tokens, cost) is recorded from the trace.

Usage:
    uv run python scripts/live_demo.py [--goal "..."] [--runs N] [--spark-url URL]
"""
from __future__ import annotations

import argparse
import json
import os
import time

from agent_forge.agent import Agent, AgentConfig
from agent_forge.providers.openai import OpenAICompatibleProvider
from agent_forge.retry import RetryPolicy
from agent_forge.sessions import render_transcript
from agent_forge.tools import ToolRegistry

DEFAULT_SPARK_URL = "http://spark-fceb:8899/v1"
DEFAULT_MODEL = "Qwen4-35B-A3B-Spark"


def build_registry() -> ToolRegistry:
    reg = ToolRegistry()

    @reg.register(description="Add two integers. op is 'add' or 'sub'.")
    def calculator(op: str, x: float, y: float) -> str:
        if op == "add":
            return str(x + y)
        if op == "sub":
            return str(x - y)
        return f"bad op: {op}"

    @reg.register(description="Look up a product name by id.")
    def lookup_product(product_id: str) -> str:
        catalog = {
            "SPX-100": "Server Power Supply, 1000W, $149.99",
            "GB-10": "DGX Spark GB10, 128GB unified memory, $3999.00",
            "MBP-M3P": "MacBook Pro M3 Pro, 18GB, $1999.00",
        }
        return catalog.get(product_id.upper(), f"unknown product: {product_id}")

    return reg


def run_once(goal: str, base_url: str, model: str, price_in: float, price_out: float):
    provider = OpenAICompatibleProvider(base_url=base_url, model=model, api_key="local-no-auth",
                                        timeout_s=120.0, temperature=0.0)
    config = AgentConfig(max_steps=6, price_per_1k_in=price_in, price_per_1k_out=price_out,
                         retry=RetryPolicy(max_attempts=2, base_delay_s=1.0))
    agent = Agent(provider=provider, tools=build_registry(), config=config)
    started = time.perf_counter()
    run = agent.run(goal)
    wall_ms = (time.perf_counter() - started) * 1000
    return run, wall_ms


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--goal", default="What is 17*23? Use the calculator tool, then answer.")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--spark-url", default=os.environ.get("AGENTFORGE_OPENAI_BASE_URL", DEFAULT_SPARK_URL))
    parser.add_argument("--model", default=os.environ.get("AGENTFORGE_OPENAI_MODEL", DEFAULT_MODEL))
    parser.add_argument("--price-per-1k-in", type=float, default=0.0)
    parser.add_argument("--price-per-1k-out", type=float, default=0.0)
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args()

    results = []
    for i in range(args.runs):
        run, wall_ms = run_once(args.goal, args.spark_url, args.model,
                                args.price_per_1k_in, args.price_per_1k_out)
        llm_steps = [s for s in run.steps if s.kind == "llm"]
        tool_steps = [s for s in run.steps if s.kind == "tool"]
        results.append({
            "run_id": run.id,
            "goal": run.goal,
            "status": run.status.value,
            "stop_reason": run.stop_reason.value if run.stop_reason else None,
            "final_output": run.final_output,
            "steps": len(run.steps),
            "llm_calls": len(llm_steps),
            "tool_calls": len(tool_steps),
            "tool_names": [t.name for t in tool_steps],
            "tokens_in": run.total_tokens_in,
            "tokens_out": run.total_tokens_out,
            "cost_usd": run.total_cost_usd,
            "wall_ms": round(wall_ms, 1),
            "llm_latency_ms": [round(s.latency_ms, 1) for s in llm_steps],
            "tool_latency_ms": [round(s.latency_ms, 1) for s in tool_steps],
        })
        if not args.json:
            print(f"--- run {i + 1}/{args.runs}: {run.id} [{run.status.value}] ---")
            print(render_transcript(run))
            print()

    if args.json:
        print(json.dumps({"goal": args.goal, "spark_url": args.spark_url,
                          "model": args.model, "results": results}, indent=2))
    else:
        summary = {
            "runs": len(results),
            "succeeded": sum(1 for r in results if r["status"] == "succeeded"),
            "mean_wall_ms": round(sum(r["wall_ms"] for r in results) / len(results), 1),
            "total_tokens_in": sum(r["tokens_in"] for r in results),
            "total_tokens_out": sum(r["tokens_out"] for r in results),
        }
        print(json.dumps(summary, indent=2))
    return 0 if all(r["status"] == "succeeded" for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
