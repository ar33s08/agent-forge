# I Built an Agent Runtime So My Agents Don't Ghost Me

You build an agent. It works in the demo. You deploy it. Two weeks later, something's wrong.

Users are getting weird outputs. Costs jumped. The agent keeps looping on the same tool call. You have no idea why because the model never showed you what it actually did step by step, nothing stops it from burning $50 on a runaway loop, and your CI doesn't know if agent behavior regressed between deploys.

I've been there. So I built AgentForge.

## The Problem Isn't the Model

The model is fine. The problem is everything around it.

What happens when the model passes garbage to a tool? In AgentForge, arguments validate against a pydantic model before your code runs. The error goes back to the model as an observation it can recover from. What if the tool crashes? It's caught, converted to `ToolResult(ok=False)`, and fed back as an observation. The agent process does not die because a tool had a bad afternoon.

What will this run cost before it gets out of hand? `max_cost_usd` and token pricing stop runaway spend. Every trace step carries its own cost. What if the loop won't stop? Two independent kill switches: `max_steps` and `max_cost_usd`. Either one buys one final synthesis turn so the run exits with an answer, not a shrug.

And what did it actually do? Full `TraceStep` stream per run — LLM calls, tool calls, latencies, tokens, cost — persisted to sqlite.

## The Solution

AgentForge is an agent runtime with the parts missing from most agent demos. It's a library, an HTTP service, and a CLI that all drive the same engine.

```bash
agent-forge --goal "What is 17*23? Use the calculator tool." --provider openai --model qwen
```

That runs a real agent against any OpenAI-compatible endpoint. You see the full trace. You know what it cost. You can gate deploys on behavior regression.

## How It Works

```
user goal ─► Agent loop ─► LlmProvider (.complete) ─► content | ToolCalls
               ▲                                            │
               └── ToolResults (observed, never raised) ◄───┘
                             │
               ToolRegistry: pydantic-validated, timed, crash-isolated
                             │
                 RunStore (sqlite): every step, token, and cent persisted
```

The model never sees an unvalidated payload. Your code never sees unvalidated arguments. Tool crashes become observations, not exceptions. Budgets stop runaway runs.

## Real Numbers

I tested it against Qwen 35B running on an NVIDIA DGX Spark.

Wall time per run was 4.8 to 17 seconds. Tokens ranged from 708 to 1093. The agent made 1 to 3 tool calls per run. The test suite has 34 tests, all passing. The eval gate passes 12 out of 12 tasks.

The agent caught that my calculator tool only supported addition and subtraction. It computed 17×23 by hand and flagged the tool results as spurious. That's the kind of behavior you want — not blind trust in tool output.

## What's Next

v0.2.0 ships live-provider CLI support for any OpenAI-compatible endpoint. The landing page is at github.com/ar33s08/agent-forge. I'm recruiting external testers and will collect feedback in the first two weeks.

## Try It

```bash
git clone https://github.com/ar33s08/agent-forge.git
cd agent-forge
uv sync --extra dev
agent-forge --goal "What is 2+2? Use the add tool."
```

No API key needed for the demo (mock provider). Point it at your own endpoint when ready.

## The Point

Agents should be something you can test, measure, and trust. Not something you hope works.

**AgentForge:** github.com/ar33s08/agent-forge

Built on an NVIDIA DGX Spark. Apache-2.0 license. Zero phone-home.
