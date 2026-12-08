"""Tests for the CLI live-provider wiring — the path that makes AgentForge a real product."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from unittest import mock

SRC= Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import httpx
import pytest

from agent_forge import cli
from agent_forge.providers.openai import OpenAICompatibleProvider


def _ns(**kw):
    defaults= {
        "provider": "mock", "goal": "test", "base_url": None, "model": None,
        "api_key": None, "temperature": None, "max_steps": 8, "max_cost_usd": None,
        "price_per_1k_in": 0.0, "price_per_1k_out": 0.0,
    }
    defaults.update(kw)
    return argparse.Namespace(**defaults)


def test_mock_provider_is_default():
    assert cli.build_provider(_ns()).__class__.__name__== "MockProvider"


def test_openai_provider_built_from_explicit_args():
    p= cli.build_provider(_ns(provider="openai", model="gpt-test", api_key="sk-x",
                                 base_url="https://local/v1", temperature=0.5))
    assert isinstance(p, OpenAICompatibleProvider)
    assert p.model== "gpt-test"
    assert p.api_key== "sk-x"
    assert p.base_url== "https://local/v1"
    assert p.temperature== 0.5


def test_openai_provider_falls_back_to_env(monkeypatch):
    monkeypatch.setenv("AGENTFORGE_OPENAI_MODEL", "env-model")
    monkeypatch.setenv("AGENTFORGE_OPENAI_API_KEY", "sk-env")
    monkeypatch.setenv("AGENTFORGE_OPENAI_BASE_URL", "https://env/v1")
    p= cli.build_provider(_ns(provider="openai"))
    assert p.model== "env-model"
    assert p.api_key== "sk-env"
    assert p.base_url== "https://env/v1"


def test_missing_model_raises_systemexit():
    with pytest.raises(SystemExit, match="missing model"):
        cli.build_provider(_ns(provider="openai"))


def test_no_key_is_allowed_for_local_endpoints():
    # vLLM / Ollama / DGX Spark accept any key; missing key must not hard-fail.
    p= cli.build_provider(_ns(provider="openai", model="qwen", api_key=None))
    assert p.api_key is None


def test_bare_invocation_prints_banner(capsys):
    rc= cli.main([])
    assert rc== 0
    out= capsys.readouterr().out
    # the DOOM wordmark renders; confirm the tagline printed
    assert "Ship LLM agents as real services" in out
    assert "agent-forge" in out.lower() or "agent_forge" in out.lower()


def test_cli_main_runs_mock_and_succeeds(capsys):
    rc= cli.main(["--goal", "What is 2+2?"])
    assert rc== 0
    out= capsys.readouterr().out
    assert "2+2= 4." in out
    assert "answer:" in out


def test_cli_main_missing_model_fails_cleanly():
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["--provider", "openai", "--goal", "hi"])
    assert "missing model" in str(excinfo.value)


def test_cli_main_openai_via_mock_transport(capsys):
    """End-to-end: real provider class, mocked HTTP, full agent run."""
    def handler(request):
        body= {
            "choices": [{"message": {"content": "done", "tool_calls": None}}],
            "usage": {"prompt_tokens": 5, "completion_tokens": 3},
        }
        return httpx.Response(200, json=body, request=request)

    class CapProvider(OpenAICompatibleProvider):
        def __init__(self, **kw):
            super().__init__(api_key="sk-test", transport=httpx.MockTransport(handler), **kw)

    with mock.patch.object(cli, "build_provider", return_value=CapProvider(model="m")):
        rc= cli.main(["--goal", "say done", "--provider", "openai"])
    assert rc== 0
    assert "done" in capsys.readouterr().out
