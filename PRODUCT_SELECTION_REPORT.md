# PRODUCT_SELECTION_REPORT.md

## Executive Summary

**Selected product: AgentForge**

AgentForge is the only candidate with a complete product stack already built: validated tool loop, execution budgets, persistent traces, HTTP service, CLI, Docker, and eval-as-CI. It solves a real, large problem — agent reliability and observability — and has the fastest path to public release.

## Scoring Matrix

| Criterion | Weight | agent-forge | contextfloor | gguf-sentinel | ediscovery-copilot | aws-cloud-ops |
|-----------|--------|-------------|--------------|---------------|-------------------|---------------|
| Existing implementation quality | 20% | 9 | 7 | 8 | 7 | 7 |
| Speed to public launch | 20% | 9 | 6 | 5 | 4 | 3 |
| Real customer problem | 20% | 9 | 6 | 5 | 4 | 3 |
| Differentiation | 15% | 8 | 7 | 6 | 5 | 4 |
| Technical depth | 15% | 8 | 7 | 8 | 6 | 5 |
| Monetization potential | 10% | 7 | 5 | 4 | 3 | 3 |
| **Weighted score** | | **8.45** | **6.45** | **5.85** | **5.05** | **4.25** |

## Evidence (from actual code audit)

### agent-forge — WINNER
- **26 tests passing**, 12/12 eval tasks, CI green (run 35139054784)
- **Complete product stack**: library + HTTP service + CLI + Docker + eval-as-CI
- **Live-provider CLI** now wired (openai/any OpenAI-compatible endpoint)
- **PyPI name free**: `agent-forge` returns 404 (can claim it)
- **Fresh-clone install verified**: uv sync, pytest, eval, CLI all work
- **Market**: Agent reliability/observability — large, growing, real problem
- **NVIDIA story**: Distributed inference on Spark + agent observability = exact fit

### contextfloor — runner-up
- Solid focused tool (context measurement + CI gate)
- Smaller market (context tuning is niche)
- Already positioned as "Flagship OSS #2" in portfolio

### gguf-sentinel — credibility piece
- Excellent single-purpose validator
- Narrow market (model artifact QA)
- Not a "product" in the developer-tool sense

### ediscovery-copilot — off-goal
- Legal domain tool, overlaps with clerk
- Not aligned with generalist AI positioning

### aws-cloud-ops — off-goal
- Cloud ops toolkit, not AI
- Wrong market for this sprint

## Product Selection Rationale

1. **AgentForge is the only candidate that can become a real product fastest** — the entire stack exists (library, service, CLI, Docker, evals, CI). The gap is packaging, docs, landing page, and launch — not engineering.

2. **Largest addressable market** — every team deploying LLM agents needs reliability tooling. Context measurement, GGUF validation, and eDiscovery are narrower niches.

3. **Natural NVIDIA story** — AgentForge + DGX Spark = distributed agent inference with observability. This is exactly what NVIDIA cares about.

4. **Free PyPI name** — `agent-forge` is unclaimed. Can launch as `pip install agent-forge`.

5. **User's hypothesis confirmed** — Arees flagged AgentForge as the leading candidate. Audit evidence supports this.

## Supporting Roles for Other Repos

- **contextfloor**: Could integrate with AgentForge as a context-budget gate (measure context overhead per agent run). Keep as separate portfolio piece.
- **gguf-sentinel**: Validate GGUF models before deployment. Keep as portfolio credibility.
- **clerk/ediscovery-copilot**: Domain-specific, keep as legal-tech credentials (not the launch vehicle).

## Target Customer

**Primary**: AI developers and small teams deploying tool-using LLM agents.

**Problem**: Agents fail silently, loop, exceed budgets, or behave inconsistently. Developers can't easily debug, monitor, or evaluate agent behavior.

**Persona**: Backend engineer at a startup or mid-size company building AI features. Has access to GPT/Claude/local models. Needs to know: "Is my agent working? What did it cost? Why did it fail?"

## MVP Scope (smallest valuable product)

**Core workflow**: Install → configure provider → run agent with tools → see trace → get results.

**Must have**:
- CLI: `agent-forge --goal "..." --provider openai --model ...`
- Mock provider for demos/tests/CI
- Trace rendering (transcript output)
- Eval harness (12 golden tasks, CI gate)

**Nice to have** (v0.3+):
- Web dashboard
- Multi-agent orchestration
- Cost analytics over time
- Team/enterprise features

**Out of scope** (for launch):
- Hosted SaaS
- User management
- Billing
- Mobile apps

## Recommended Launch Path

1. **v0.2.0 release** — Add live-provider CLI, polish docs, bump version
2. **Landing page** — Simple, technical, GitHub-focused
3. **GitHub release** — v0.2.0 with changelog
4. **Announcement** — HN Show, Reddit r/LocalLLaMA, LinkedIn
5. **External testers** — Recruit 5+ developers, collect feedback
6. **Iterate** — Fix usability issues, improve docs

## Monetization Model (for analysis)

**Open-source core + paid hosted/service**:
- Free: Library, CLI, eval harness, self-hosted service
- Paid: Hosted dashboard, team features, usage-based pricing
- Rationale: Developer tools succeed via open-source adoption + enterprise upsell

**Alternative**: Fully open-source, no monetization (build reputation first)
- Rationale: NVIDIA portfolio value > direct revenue for now

## Decision

**Launch AgentForge as the primary product.** Keep contextfloor and gguf-sentinel as supporting portfolio pieces. Don't try to launch everything simultaneously — one product, executed well, beats three half-launched.
