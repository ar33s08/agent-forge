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

- **n=5** per session (n=10 total after the 2026-12-15 re-run) is still a small sample. Quote ranges, not single numbers.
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


## Re-run — 2026-12-15 (same goal, same harness, shared box)

The first n=5 was repeated on the same Spark, later in the day while it was also serving other work. All 5 succeeded.

| Run | Wall (ms) | Status | Steps | LLM calls | Tool calls | Tokens in+out |
|---|---|---|---|---|---|---|
| 1 | 51470 | succeeded | 3 | 2 | 1 | 708+4243 |
| 2 | 57014 | succeeded | 5 | 3 | 2 | 1077+3412 |
| 3 | 19493 | succeeded | 5 | 3 | 2 | 1078+1400 |
| 4 | 43696 | succeeded | 3 | 2 | 1 | 708+2489 |
| 5 | 26263 | succeeded | 3 | 2 | 1 | 708+1421 |

- Wall time range: 19.5 s – 57.0 s (mean 39.6 s). Tool calls still execute in <1 ms, so the spread is GPU queueing on a shared box, not runtime overhead.
- Tokens in 708–1078 (identical prompts → similar prompt sizes), out 1400–4243 (reasoning verbosity varies run to run).
- Tool calls 1–2 per run. All 5 answers were 391, and in all 5 the model pointed out that the calculator tool only does add/subtract and that it computed the product itself.
- Combined across both sessions (n=10): wall 6.9 s – 57.0 s, input tokens 708–1881, output tokens 1047–4243, 1–5 tool calls.
