# PRODUCT_REQUIREMENTS.md — AgentForge v0.2.0 MVP

## Product Name
AgentForge

## One-Sentence Description
Ship LLM agents as real services with validated tool dispatch, execution budgets, persistent traces, and eval-as-CI.

## Target User
AI developers and small teams deploying tool-using LLM agents in production.

## Customer Problem
Agent workflows fail silently. Developers can't easily answer:
- Why did my agent fail?
- What tools did it actually execute?
- How much did it cost?
- Did it loop or get stuck?
- Did a deploy change agent behavior?

## Existing Alternatives
- LangSmith / Langfuse: hosted SaaS, expensive, no budget enforcement
- Custom scripts: fragile, no traceability, no eval gates
- Agent frameworks (LangChain, CrewAI): focus on orchestration, not reliability

## Why AgentForge Is Useful
- Self-hosted, no phone-home, no per-seat pricing
- Budget enforcement (steps + dollars) built in
- Eval-as-CI: fails the build when agent behavior regresses
- Three front doors: library, HTTP service, CLI — one engine
- Traces are first-class artifacts (sqlite, queryable, renderable)

## Core Use Cases
1. Run a single agent task locally with full trace
2. Deploy an agent as an HTTP service with auth
3. Gate a deploy on agent behavior regression (eval-as-CI)
4. Debug why an agent failed (full trace, tokens, cost per step)

## User Stories

### US-1: Run an agent from the CLI
As a developer, I want to run an agent task from my shell and see the full trace so I can understand what happened.

**Acceptance criteria:**
- `agent-forge --goal "..."` runs the agent and prints the trace
- Trace shows: LLM calls, tool calls, tokens, cost, latency per step
- Exit code 0 on success, 1 on failure

### US-2: Use an OpenAI-compatible provider
As a developer, I want to point AgentForge at any OpenAI-compatible endpoint (OpenAI, vLLM, Ollama, DGX Spark) so I can use my own models.

**Acceptance criteria:**
- `--provider openai --base-url ... --model ...` works
- Env vars `AGENTFORGE_OPENAI_BASE_URL`, `AGENTFORGE_OPENAI_MODEL`, `AGENTFORGE_OPENAI_API_KEY` work
- Missing model fails fast with a clear error (not a doomed HTTP call)

### US-3: Run an agent via the HTTP service
As a developer, I want to expose my agent as an HTTP service so other systems can call it.

**Acceptance criteria:**
- FastAPI service with auth (X-API-Key), rate limiting, healthcheck
- POST /v1/runs executes an agent and returns the persisted run
- GET /v1/runs/{id} returns the full trace
- GET /v1/stats returns aggregate metrics

### US-4: Gate a deploy on agent behavior
As a tech lead, I want CI to fail if agent behavior regresses so I don't ship broken agents.

**Acceptance criteria:**
- `scripts/run_eval.py` runs 12 golden tasks
- Exits 1 if pass_rate, tool_selection, or budget_compliance drops below 1.00
- Works in CI (GitHub Actions) with no API tokens (MockProvider)

### US-5: Install with one command
As a new user, I want to install AgentForge and run it immediately.

**Acceptance criteria:**
- `pip install agent-forge` works (when on PyPI)
- `uv sync --extra dev` works from a fresh clone
- `agent-forge --version` prints the version
- `agent-forge --goal "What is 2+2?"` works out of the box (mock provider)

## Non-Functional Requirements
- **Performance:** Agent loop overhead < 50ms per step (excluding LLM latency)
- **Reliability:** Tool crashes are caught and fed back as observations (agent never dies)
- **Security:** API keys via env vars, no secrets in traces, loopback-only Docker bind
- **No telemetry:** Zero phone-home, traces stay in your sqlite file
- **Python:** >= 3.11

## MVP Scope (v0.2.0)
**IN:**
- Live-provider CLI (openai/any OpenAI-compatible)
- Mock provider for demos/tests/CI
- Trace rendering (transcript output)
- Eval harness with 12 golden tasks
- HTTP service with auth + rate limiting
- Docker image + compose file
- Quick-start documentation

**OUT (v0.3+):**
- Web dashboard
- Multi-agent orchestration
- Team management
- Billing
- Hosted SaaS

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

## Acceptance Criteria (Definition of Done for MVP)
1. A stranger can clone the repo, `uv sync --extra dev`, and run the CLI demo
2. A stranger can point it at their own OpenAI-compatible endpoint
3. All 34 tests pass
4. Eval gate: 12/12 tasks pass
5. CI is green
6. Docker image builds and runs
7. README has working quick-start examples

## Monetization (for MONETIZATION_ANALYSIS.md)
- Open-source core (Apache-2.0)
- Potential: hosted dashboard, team features, enterprise support
- Timing: establish value first, charge later
