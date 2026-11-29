# adaptive-llm-router

**Pick the right LLM configuration for every prompt — not just the model, but the effort level, thinking and tools too.**

Most applications send every request to one expensive, fixed configuration: the largest model, high effort, thinking on, every tool attached. Easy prompts ("hi", "translate this", "what is X?") then cost as much as hard ones. `adaptive-llm-router` looks at each prompt and chooses:

| Decision | Options |
| --- | --- |
| **Model tier** | small / medium / large (e.g. Claude Haiku, Sonnet, Opus) |
| **Effort** | `low`, `medium`, `high`, `xhigh`, `max` |
| **Thinking** | on (adaptive) / off |
| **Tools** | only the tools the prompt actually needs (web search, code execution, …) |
| **Token budget** | `max_tokens` scaled to the task |

Every decision comes with a difficulty score and human-readable reasons, so routers can be audited and compared.

> **Status: early stage (v0.1).** This is the open-source part of my senior thesis on adaptive LLM routing (Computer Engineering, Kütahya Health Sciences University). The first strategy is a transparent rule-based router; learned routers and a quality benchmark are on the roadmap below. Feedback and contributions are very welcome.

## Install

```bash
pip install adaptive-llm-router              # core, zero dependencies
pip install "adaptive-llm-router[anthropic]" # + Claude API adapter
```

From source:

```bash
git clone https://github.com/yusaydin/adaptive-llm-router
cd adaptive-llm-router
pip install -e ".[dev]"
pytest
```

## Quick start

```python
from adaptive_router import RuleBasedRouter

router = RuleBasedRouter()
decision = router.route("Design a rate limiter for a distributed API. Explain the trade-offs step by step.")

print(decision.config)
# RouteConfig(model='claude-opus-5-5', tier='large', effort='high', thinking=True, tools=[], max_tokens=8192)
print(decision.reasons)
# ['code detected +0.20', '4 reasoning marker(s) +0.48']
```

### Send it to Claude

```python
import anthropic
from adaptive_router import RuleBasedRouter
from adaptive_router.adapters import to_messages_kwargs

client = anthropic.Anthropic()
router = RuleBasedRouter()

prompt = "Merhaba! Bugün nasılsın?"
response = client.messages.create(**to_messages_kwargs(router.route(prompt), prompt))
```

The adapter targets the current Claude API: thinking is sent as `{"type": "adaptive"}` and its depth is controlled with `output_config.effort`. Pass `max_effort="high"` to clamp effort for models that don't support `xhigh`/`max`, and `tool_definitions={...}` to map router tool names to real tool definitions.

### Command line

```bash
adaptive-router "What's the latest euro exchange rate today?"
```

```json
{
  "strategy": "rule_based",
  "difficulty": 0.0,
  "config": { "model": "claude-haiku-5-5", "tier": "small", "effort": "low", "thinking": false, "tools": ["web_search"], "max_tokens": 1024 },
  ...
}
```

### Use your own models

```python
from adaptive_router import ModelCatalog, ModelSpec, RuleBasedRouter

catalog = ModelCatalog({
    "small":  ModelSpec("my-small-model", "small", relative_cost=1),
    "medium": ModelSpec("my-medium-model", "medium", relative_cost=3),
    "large":  ModelSpec("my-large-model", "large", relative_cost=8),
})
router = RuleBasedRouter(catalog=catalog)
```

Difficulty bands, tool triggers and the catalog are all configurable.

## How the rule-based router works

1. **Feature extraction** (`features.py`): length, code, math/proofs, reasoning verbs ("explain", "compare", "design", "neden", "karşılaştır"…), sub-task lists, number of questions, and greeting/lookup patterns. English and Turkish are both supported. No model call is needed, so it takes microseconds.
2. **Difficulty score** in `[0, 1]` from weighted features, with each contribution recorded in `reasons`.
3. **Band mapping**: the score selects tier, effort, thinking and `max_tokens`.
4. **Tool selection**: tools are enabled only when their trigger keywords appear.

## Benchmark (early)

```bash
python benchmarks/evaluate.py
```

| Router | Tier accuracy | Relative cost |
| --- | --- | --- |
| fixed (always largest model) | 33% | 100% |
| rule_based | 83% | 53% |

⚠️ These numbers come from an **18-prompt seed set I wrote by hand** (`benchmarks/seed_prompts.jsonl`), the same set I used to tune the rules, so they show that the pipeline works, **not** how well the router generalizes. Costs use the placeholder `relative_cost` weights in `ModelCatalog`, not real prices. A proper benchmark with held-out prompts and answer-quality judging is the next milestone.

## Roadmap

- [x] Rule-based router with auditable reasons
- [x] Fixed-configuration baseline
- [x] Claude Messages API adapter (model, effort, adaptive thinking, tools)
- [x] CLI and offline routing benchmark
- [ ] Larger, held-out prompt set labeled by difficulty (open dataset)
- [ ] Answer-quality evaluation: run each configuration and judge the answers (cost vs. quality curves)
- [ ] LLM-as-judge router (a small model decides the configuration)
- [ ] Trained lightweight difficulty classifier (fast, no LLM call), using labels from the judge
- [ ] Comparison with existing routers
- [ ] Adapters for other providers (OpenAI-compatible APIs)

## Contributing

Issues, ideas and pull requests are welcome, especially labeled prompts for the benchmark, new routing strategies and provider adapters. Run `pytest` before opening a PR.

## License

[MIT](LICENSE) © 2026 Yusuf Aydın
