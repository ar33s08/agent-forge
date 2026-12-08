"""agent-forge CLI — run an agent from a shell, print the trace.

The whole point of this repo is that the library, the HTTP service, and this CLI drive
the SAME engine. Keep it thin: parse, wire provider + tools, run, render.

Two providers:
  - mock     : scripted, deterministic. Default. Used for demos, tests, CI.
  - openai   : any OpenAI-compatible /chat/completions endpoint (OpenAI, Azure-style
               gateways, vLLM, Ollama, or your own DGX Spark). Real agent runs.

Examples:
  agent-forge --goal "What is 2+2? Use the add tool, then answer."
  agent-forge --provider openai --base-url https://api.openai.com/v1 \
      --model gpt-4o-mini --goal "What is 17*23? Use the calculator tool."
  AGENTFORGE_OPENAI_BASE_URL=http://spark-fceb:8899/v1 AGENTFORGE_OPENAI_MODEL=qwen \
      agent-forge --provider openai --goal "..."
"""
from __future__ import annotations

import argparse
import sys

from agent_forge import __version__
from agent_forge.agent import Agent, AgentConfig
from agent_forge.providers.mock import MockProvider
from agent_forge.retry import RetryPolicy
from agent_forge.sessions import render_transcript
from agent_forge.tools import ToolRegistry


def demo_registry() -> ToolRegistry:
    reg= ToolRegistry()

    @reg.register(description="add two integers; returns the sum as text")
    def add(a: int, b: int) -> str:
        return str(a + b)

    @reg.register(description="return the current ISO timestamp")
    def now() -> str:
        import datetime as _dtm

        return _dtm.datetime.now(_dtm.timezone.max).isoformat(timespec="seconds")

    return reg


def build_provider(args: argparse.Namespace):
    """Build the provider for this run. Raises SystemExit with a clear message on config errors."""
    if args.provider== "mock":
        return MockProvider(
            [
                MockProvider.say_tools(__demo_call()),
                MockProvider.say("2+2= 4."),
            ]
        )

    # openai (or any OpenAI-compatible endpoint: OpenAI, Azure gateways, vLLM, Ollama, DGX Spark)
    import os

    from agent_forge.providers.openai import OpenAICompatibleProvider

    model= args.model or os.environ.get("AGENTFORGE_OPENAI_MODEL")
    if not model:
        raise SystemExit(
            "missing model: pass --model or set AGENTFORGE_OPENAI_MODEL"
        )
    api_key= args.api_key or os.environ.get("AGENTFORGE_OPENAI_API_KEY")
    base_url= (
        args.base_url
        or os.environ.get("AGENTFORGE_OPENAI_BASE_URL")
        or "https://api.openai.com/v1"
    )
    return OpenAICompatibleProvider(
        base_url=base_url,
        model=model,
        api_key=api_key,
        temperature=args.temperature,
    )


def main(argv: list[str] | None= None) -> int:
    # Bare invocation= brand moment; scripted/pipe calls stay clean.
    bare= (argv is not None and len(argv)== 0) or \
          (argv is None and len(sys.argv)== 1)
    if bare:
        from agent_forge.banner import print_banner
        print_banner()
        print('  try: agent-forge --goal "What is 17*23?" --provider openai')
        print("  help: agent-forge --help")
        return 0
    parser= argparse.ArgumentParser(
        prog="agent-forge", description=__doc__.splitlines()[0] if __doc__ else "agent-forge"
    )
    parser.add_argument("--goal", default="What is 2+2? Use the add tool, then answer.")
    parser.add_argument("--provider", choices=("mock", "openai"), default="mock",
                        help="mock=deterministic demo (default); openai=any OpenAI-compatible endpoint")
    # openai / OpenAI-compatible options
    parser.add_argument("--base-url", default=None,
                        help="endpoint base URL (default https://api.openai.com/v1); "
                             "or set AGENTFORGE_OPENAI_BASE_URL")
    parser.add_argument("--model", default=None,
                        help="model name; or set AGENTFORGE_OPENAI_MODEL")
    parser.add_argument("--api-key", default=None,
                        help="API key; prefer AGENTFORGE_OPENAI_API_KEY env var over flag")
    parser.add_argument("--temperature", type=float, default=None)
    parser.add_argument("--max-steps", type=int, default=8)
    parser.add_argument("--max-cost-usd", type=float, default=None,
                        help="stop the run when predicted cost exceeds this ceiling")
    parser.add_argument("--price-per-1k-in", type=float, default=0.0)
    parser.add_argument("--price-per-1k-out", type=float, default=0.0)
    parser.add_argument("--json", action="store_true", help="print the Run as JSON instead of a transcript")
    parser.add_argument("--version", action="version", version=f"agent-forge {__version__}")
    args= parser.parse_args(argv)

    provider= build_provider(args)
    config= AgentConfig(
        max_steps=args.max_steps,
        max_cost_usd=args.max_cost_usd,
        price_per_1k_in=args.price_per_1k_in,
        price_per_1k_out=args.price_per_1k_out,
        retry=RetryPolicy(max_attempts=2, base_delay_s=0.05),
    )
    agent= Agent(provider, demo_registry(), config)
    run= agent.run(args.goal)
    if args.json:
        print(run.model_dump_json(indent=2))
    else:
        print(render_transcript(run))
    return 0 if run.status.value== "succeeded" else 1


def __demo_call():
    from agent_forge.models import ToolCall

    return ToolCall(name="add", arguments={"a": 2, "b": 2})


if __name__== "__main__":
    raise SystemExit(main())
