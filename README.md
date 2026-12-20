# AgentForge

AgentForge is a small Python runtime for LLM agents that use tools. It checks tool calls before they run, feeds failures back to the model, limits runaway loops, and saves a trace of each run.

I kept rewriting the same wrapper for different agent projects. This is the version I kept.

## Quickstart

Requires Python 3.11+ and [uv](https://github.com/astral-sh/uv).

```bash
git clone https://github.com/ar33s08/agent-forge.git
cd agent-forge
uv sync --extra dev
uv run agent-forge --goal "What is 2+2? Use the add tool, then answer."
```

The default provider is a mock, so the demo runs without an API key.

## What it does

When the model asks to use a tool, AgentForge:

- Validates the arguments against the function's type annotations.
- Runs the tool and returns its output to the model.
- Turns bad arguments, unknown tools, and tool crashes into error observations instead of killing the run.
- Stops the loop when `max_steps` or `max_tool_calls` is reached, or when estimated spend reaches `max_cost_usd`.
- Saves the run, tool calls, token counts, latency, and estimated cost in SQLite.

The cost limit is checked between model calls. It reduces runaway spend, but it is not a real-time spending cap.

## Three ways to run it

The same engine has three front doors:

- Python library for custom tools and providers.
- CLI for local runs.
- FastAPI service for HTTP access.

## Run with a real model

Set the provider variables, then start a run:

```bash
export AGENTFORGE_OPENAI_MODEL=gpt-4o-mini
export AGENTFORGE_OPENAI_BASE_URL=https://api.openai.com/v1
export AGENTFORGE_OPENAI_API_KEY=your_key
uv run agent-forge --provider openai --goal "What is 12 + 30?"
```

AgentForge also works with OpenAI-compatible endpoints, including local serving stacks.

## Checks

```bash
uv run pytest -q
uv run python scripts/run_eval.py
```

Current local result: 35 tests passed and all 12 eval tasks passed.

## DGX Spark benchmark

See [BENCHMARK.md](BENCHMARK.md) for measured runs on Qwen4-35B-A3B-Spark. The sample is small and the hardware is shared, so treat the latency numbers as a starting point, not a hosted-cloud comparison.

## Safety

Tools execute in your process. AgentForge validates arguments but does not sandbox them. Do not expose the HTTP service publicly without authentication and a gateway.

## License

Apache-2.0
