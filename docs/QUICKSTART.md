# AgentForge Quick Start

## What is AgentForge?

AgentForge is an agent runtime with the parts missing from 90% of agent demos: validated tool dispatch, per-tool failure isolation, run budgets (steps and dollars), persistent traces, an auth'd HTTP API, Docker, and an eval suite wired into CI.

## Install

### From source (development)
```bash
git clone https://github.com/ar33s08/agent-forge.git
cd agent-forge
uv sync --extra dev
```

### From PyPI (when published)
```bash
pip install agent-forge
```

### Via Docker
```bash
docker compose up
```

## Quick Demo (mock provider — no API key needed)
```bash
agent-forge --goal "What is 2+2? Use the add tool, then answer."
```

Output:
```
# run run_xxx [succeeded] stop=completed
goal: What is 2+2? Use the add tool, then answer.
- LLM mock | 0ms | tok 10+5 $0.0000
    in : What is 2+2? Use the add tool, then answer.
    out: [tool calls]
- TOOL add | 0ms
    in : {'a': 2, 'b': 2}
    out: 4
- LLM mock | 0ms | tok 10+10 $0.0000
    in : 4
    out: 2+2= 4.
total: 20+15 tok, $0.0000
answer: 2+2= 4.
```

## Run with a Real LLM

### OpenAI
```bash
export AGENTFORGE_OPENAI_API_KEY=***
agent-forge --provider openai --model gpt-4o-mini --goal "What is 17*23?"
```

### vLLM / Ollama / any OpenAI-compatible endpoint
```bash
export AGENTFORGE_OPENAI_BASE_URL=http://localhost:8000/v1
export AGENTFORGE_OPENAI_MODEL=your-model-name
agent-forge --provider openai --goal "What is 17*23?"
```

### DGX Spark (Qwen via vLLM)
```bash
export AGENTFORGE_OPENAI_BASE_URL=http://spark-fceb:8899/v1
export AGENTFORGE_OPENAI_MODEL=qwen
agent-forge --provider openai --goal "What is 17*23?"
```

## Run as a Service

```python
from agent_forge.providers.openai import OpenAICompatibleProvider
from agent_forge.server.app import create_app
from agent_forge.tools import ToolRegistry

tools = ToolRegistry()
# ... register tools ...

APP = create_app(
    provider_factory=lambda: OpenAICompatibleProvider.from_env(model="gpt-4o-mini"),
    tools=tools,
    api_keys=["your-secret-key"],
    store_path="runs.db",
)
```

```bash
uvicorn my_service:APP --port 8080
```

## Run the Eval Gate

```bash
uv run python scripts/run_eval.py
```

Exits 1 if any gate slips (pass_rate, tool_selection, budget_compliance).

## Key Concepts

- **Budgets:** `max_steps` bounds the loop, `max_cost_usd` bounds the wallet
- **Traces:** Every step is persisted to sqlite — queryable, renderable, exportable
- **Tool validation:** Arguments are validated against pydantic models before execution
- **Crash isolation:** Tool crashes become `ToolResult(ok=False)` observations, not exceptions
- **Eval-as-CI:** Golden task pack fails the build on behavior regression

## Next Steps

- [Product Strategy](PRODUCT_STRATEGY.md)
- [Product Requirements](PRODUCT_REQUIREMENTS.md)
- [Sprint Tracker](NVIDIA_PRODUCT_SPRINT_TRACKER.md)
- [GitHub Actions CI](.github/workflows/ci.yml)
