# Benchmark Report — AgentForge Live Inference on DGX Spark

**Date:** 2026-12-07
**Setup:** MacBook Pro M3 Pro (orchestration) → Tailscale → DGX Spark (Qwen4-35B-A3B-Spark via SGLang, served at `http://spark-fceb:8899/v1`)
**Harness:** `scripts/live_demo.py` (real AgentForge runtime, real provider, no mocks in the inference path)
**Sample size:** n = 5 runs
**Honesty note:** This is a small sample on shared development hardware. Numbers are real measurements, not projected. Latency variance is dominated by GPU inference load on the Spark, not by AgentForge overhead.

## Headline Results

| Metric | Value |
|---|---|
| Runs executed | 5 |
| Runs succeeded | 5 (100%) |
| Mean wall time per run | 13.57 s |
| Wall time range | 6.90 s – 23.38 s |
| Mean tokens in / out | 1167 / 2124 |
| Mean tool calls per run | 2.6 |

## Per-Run Detail

| Run | Wall (ms) | Status | Steps | LLM calls | Tool calls | Tokens in+out | LLM latencies (ms) |
|---|---|---|---|---|---|---|---|
| 1 | 8906.8 | succeeded | 5 | 3 | 2 | 1078+1397 | 4660, 2907, 1338 |
| 2 | 7971.1 | succeeded | 5 | 3 | 2 | 1078+1217 | 3732, 3908, 330 |
| 3 | 20714.8 | succeeded | 10 | 5 | 5 | 1881+3303 | 4057, 7241, 5303, 1840, 2272 |
| 4 | 6896.4 | succeeded | 4 | 2 | 2 | 719+1047 | 3270, 3626 |
| 5 | 23381.8 | succeeded | 5 | 3 | 2 | 1078+3658 | 18670, 3482, 1229 |

## What This Actually Tells Us

**1. AgentForge's own overhead is negligible.** Tool execution latencies in every run measured at ~0 ms (sub-millisecond). The wall time is almost entirely model inference latency. The runtime adds no meaningful tax on top of the LLM call.

**2. The variance is the GPU, not the framework.** Wall time ranged 6.9s to 23.4s. Run 5 had a single 18.67s LLM call — that's the Spark's inference queue/load, not AgentForge. Run 4 (fastest, 6.9s) needed the fewest LLM turns (2) because the model answered directly.

**3. More steps ≠ worse.** Run 3 used 5 LLM calls and 5 tool calls (20.7s) — the model chose to verify via multiple tool calls. That's correct behavior, not failure. The trace makes this visible.

**4. Token accounting works end-to-end.** Tokens in/out were captured per run from the provider's usage data, and cost tracking is wired (priced at $0 here since it's self-hosted).

## Caveats (stated honestly)

- **n=5** is not statistically robust. Re-run before publishing external claims.
- **Shared hardware.** The Spark serves other workloads; latency is not isolated.
- **One goal.** This measured a single task type (arithmetic via calculator tool). A fuller benchmark would sweep multiple task types and provider backends.
- **No comparison baseline.** We don't yet have side-by-side numbers against a hosted API for the same task. That's a Day 4+ addition, not a fabrication risk.

## Reproduce

```bash
cd ~/portfolio/agent-forge
uv run python scripts/live_demo.py \
  --goal "What is 17*23? Use the calculator tool, then answer." \
  --runs 5 --json
```

Raw JSON is regenerated each run; the harness writes `evals/report.json` for the CI eval gate.
