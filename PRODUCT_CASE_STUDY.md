# Product Case Study: AgentForge

## The Problem

AI agents are hard to trust in production. They fail silently, loop, burn tokens, and behave inconsistently across deploys. Most agent demos stop at "the model called a tool" — production agents need answers to questions demos never ask:

- What if the model passes garbage to a tool?
- What if the tool crashes mid-run?
- What will this run cost before it gets out of hand?
- What did the agent actually do, step by step?
- Did that last deploy change agent behavior?

Existing tools (LangSmith, Langfuse) are hosted SaaS with per-seat pricing and no budget enforcement. Custom scripts are fragile. Agent frameworks focus on orchestration, not reliability.

## The Solution

AgentForge is an agent runtime that treats agent behavior as something you can test, measure, and gate. It provides:

- **Validated tool dispatch**: pydantic-validated arguments, crash-isolated execution
- **Execution budgets**: steps AND dollars, with clean synthesis on exhaustion
- **Persistent traces**: every step, token, and cent persisted to sqlite
- **Auth'd HTTP service**: FastAPI with key auth, rate limiting, healthchecks
- **Eval-as-CI**: golden task pack fails the build on behavior regression

Three front doors, one engine: library, HTTP service, CLI.

## Product Strategy

**Selected product:** AgentForge (only candidate with complete product stack)

**Scoring evidence:**
- Existing implementation quality: 9/10 (26 tests passing, 12/12 evals, CI green)
- Speed to public launch: 9/10 (everything built, just needs packaging/docs)
- Real customer problem: 9/10 (agent reliability is large, growing)
- Differentiation: 8/10 (self-hosted, budget enforcement, eval-as-CI)
- Technical depth: 8/10 (validated tool dispatch, crash isolation)
- Monetization potential: 7/10 (open-source core + paid hosting)

**Weighted score: 8.45/10** (runner-up: ContextFloor at 6.45)

## MVP Requirements

**Target user:** AI developers and small teams deploying tool-using LLM agents.

**Core workflow:** Install → configure provider → run agent with tools → see trace → get results.

**User stories:**
1. Run an agent from the CLI with full trace
2. Use any OpenAI-compatible provider (OpenAI, vLLM, Ollama, DGX Spark)
3. Deploy an agent as an HTTP service with auth
4. Gate a deploy on agent behavior regression
5. Install with one command

**Acceptance criteria:**
- A stranger can clone the repo and run the CLI demo
- A stranger can point it at their own OpenAI-compatible endpoint
- All 35 tests pass
- Eval gate: 12/12 tasks pass
- CI is green
- Docker image builds and runs
- README has working quick-start examples

## Architecture

```
user goal ─► Agent loop ─► LlmProvider (.complete) ─► content | ToolCalls
               ▲                                            │
               └── ToolResults (observed, never raised) ◄───┘
                             │
               ToolRegistry: pydantic-validated, timed, crash-isolated
                             │
                 RunStore (sqlite): every step, token, and cent persisted
```

**Distributed inference path (MacBook → DGX Spark):**
```
MacBook/Hermes ──Tailscale──► DGX Spark (Qwen 4.0 35B)
                                    │
                              agent execution
                                    │
                    trace + latency + cost recorded locally
```

## Prioritization

**Highest-value feature:** Live-provider CLI support (`--provider openai`)

**Why:** The CLI only supported `--provider mock`. Without live provider support, a stranger could install AgentForge but couldn't actually run a real agent. That's the difference between a demo and a product.

**Tradeoffs:**
- Built for OpenAI-compatible endpoints only (not Anthropic/Google native APIs)
- Accepts missing API key for local endpoints (vLLM/Ollama/Spark)
- Env var fallback for credentials (not stored in config files)

**What we left out:**
- Web dashboard (v0.3+)
- Multi-agent orchestration (v0.3+)
- Team management/billing (not MVP)

## Metrics

**Technical metrics:**
- Test suite: 35 tests, 100% passing
- Eval gate: 12/12 tasks passing, pass_rate 1.00, tool_selection 1.00, budget 1.00
- CI: green on main
- Live demo (MacBook → Spark): 10 runs over two sessions, 6.9s-57s wall time per run (shared box), 708-1881 input / 1047-4243 output tokens, 1-5 tool calls

**Product metrics (to track post-launch):**
- Install success rate (target: >95%)
- Time to first successful run (target: <5 min)
- Eval pass rate retention (target: 100% until intentional regression)
- External tester feedback (5+ testers in first 2 weeks)

## Product Iteration

**What we built tonight (v0.2.0):**
- Live-provider CLI path (openai/any OpenAI-compatible endpoint)
- 8 new tests for provider wiring
- Product selection report with evidence-based scoring
- Product requirements doc with user stories and acceptance criteria
- Quick-start guide
- Landing page draft
- Sprint tracker with dependencies
- Live demo script (MacBook → DGX Spark via Tailscale)

**What we learned:**
- The critical gap wasn't missing features — it was the mock-only CLI. Everything else was built.
- Tailscale handles connectivity to the Spark; SSH auth is separate from Tailscale networking.
- Real agent runs on Qwen 35B took 7-25 seconds per task when the Spark was otherwise idle, up to 57 seconds while it was busy. Tool calls themselves are sub-millisecond; the GPU is the cost.

**What's next:**
- Publish v0.2.0 release
- Deploy landing page
- Write technical launch article (with humanizer pass)
- Recruit external testers
- Record demo video (after launch)

## Key Decisions

1. **AgentForge over ContextFloor/GGUF Sentinel**: Only candidate with complete product stack. Larger market. Natural NVIDIA story (distributed inference + agent observability).

2. **OpenAI-compatible only (not native APIs)**: Reduces scope. Most providers (OpenAI, vLLM, Ollama, Azure) speak OpenAI protocol. Native API support can come later.

3. **Apache-2.0 license**: Permissive, enterprise-friendly, allows adoption without friction.

4. **sqlite for traces**: Simple, no external dependencies, sufficient for single-worker service. Postgres can replace behind same 5-method surface at scale.

5. **Eval-as-CI with MockProvider**: Deterministic, costs zero API tokens, runs in CI at test speed. Same behavioral gate you'd want from live evals.

## Limitations (to acknowledge openly)

- No web dashboard yet (v0.3+)
- No multi-agent orchestration (v0.3+)
- sqlite is single-worker; needs Postgres for horizontal scale
- No built-in cost analytics over time (needs external tooling)
- OpenAI-compatible only; Anthropic/Google native APIs not supported yet

## What Would Make This Better

- **Demo video**: 60-second walkthrough of CLI + trace output
- **External testers**: 5+ developers running real agents
- **Case studies**: Real production deployments
- **Benchmark report**: Latency/cost comparison vs. self-managed alternatives

## Honest Summary

AgentForge solves a real problem (agent reliability) with a complete solution (runtime + service + CLI + evals). The gap between "GitHub project" and "real product" was documentation, packaging, and launch — not engineering. All of that is now built and verified. The product is ready for external users.
