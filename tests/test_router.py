import json

import pytest

from adaptive_router import (
    FixedRouter,
    ModelCatalog,
    ModelSpec,
    RouteConfig,
    RuleBasedRouter,
    extract_features,
)
from adaptive_router.adapters import to_messages_kwargs
from adaptive_router.cli import main as cli_main


@pytest.fixture
def router():
    return RuleBasedRouter()


def test_greeting_goes_to_small_model(router):
    d = router.route("Hi there!")
    assert d.config.tier == "small"
    assert d.config.effort == "low"
    assert d.config.thinking is False


def test_turkish_greeting_goes_to_small_model(router):
    assert router.route("Merhaba, nasılsın?").config.tier == "small"


def test_hard_design_prompt_goes_to_large_model(router):
    prompt = (
        "Design a distributed cache. Explain the trade-offs, analyze failure modes "
        "step by step and compare two eviction strategies."
    )
    d = router.route(prompt)
    assert d.config.tier == "large"
    assert d.config.thinking is True
    assert d.difficulty > 0.55


def test_code_raises_difficulty(router):
    plain = router.route("Tell me about rivers.")
    code = router.route("Debug this python function: def f(x): return x +")
    assert code.difficulty > plain.difficulty
    assert any("code" in r for r in code.reasons)


def test_tools_selected_by_triggers(router):
    d = router.route("What is the latest Bitcoin price today?")
    assert "web_search" in d.config.tools
    assert "code_execution" not in d.config.tools


def test_difficulty_is_bounded(router):
    huge = "Explain and analyze and compare and design. " * 500 + "```code```"
    d = router.route(huge)
    assert 0.0 <= d.difficulty <= 1.0


def test_empty_prompt(router):
    d = router.route("")
    assert d.config.tier == "small"
    assert extract_features("").approx_tokens == 0


def test_custom_catalog():
    catalog = ModelCatalog(
        {
            "small": ModelSpec("tiny-model", "small", 1),
            "medium": ModelSpec("mid-model", "medium", 2),
            "large": ModelSpec("big-model", "large", 4),
        }
    )
    assert RuleBasedRouter(catalog=catalog).route("hello").config.model == "tiny-model"


def test_fixed_router_is_constant():
    r = FixedRouter()
    a, b = r.route("hi"), r.route("prove fermat's last theorem")
    assert a.config == b.config
    assert a.config.model == "claude-opus-5-5"


def test_invalid_effort_rejected():
    with pytest.raises(ValueError):
        RouteConfig(model="m", tier="small", effort="turbo", thinking=False)


def test_anthropic_adapter_hard_prompt(router):
    d = router.route("Design and analyze a step by step plan, compare trade-offs and explain why.")
    kwargs = to_messages_kwargs(d, "prompt", tool_definitions={})
    assert kwargs["model"] == d.config.model
    assert kwargs["output_config"] == {"effort": d.config.effort}
    assert kwargs["thinking"] == {"type": "adaptive"}
    assert kwargs["messages"] == [{"role": "user", "content": "prompt"}]
    assert "tools" not in kwargs


def test_anthropic_adapter_easy_prompt_omits_thinking(router):
    kwargs = to_messages_kwargs(router.route("hi"), "hi")
    assert "thinking" not in kwargs
    assert kwargs["output_config"]["effort"] == "low"


def test_anthropic_adapter_tools_and_clamp(router):
    d = router.route("What's the latest news today? " + "Explain, analyze, compare, design. " * 40)
    tool_def = {"type": "web_search_20250305", "name": "web_search"}
    kwargs = to_messages_kwargs(d, "x", tool_definitions={"web_search": tool_def}, max_effort="high")
    assert kwargs["tools"] == [tool_def]
    assert kwargs["output_config"]["effort"] in ("low", "medium", "high")


def test_cli_outputs_json(capsys):
    assert cli_main(["Merhaba"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["config"]["tier"] == "small"
    assert out["strategy"] == "rule_based"
