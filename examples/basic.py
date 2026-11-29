"""Route a few prompts and print the chosen configuration.

To actually call Claude, install the extra (`pip install "adaptive-llm-router[anthropic]"`),
set ANTHROPIC_API_KEY and pass --send.
"""

import sys

from adaptive_router import RuleBasedRouter
from adaptive_router.adapters import to_messages_kwargs

PROMPTS = [
    "Merhaba!",
    "Write a Python function that reverses a linked list.",
    "Design a multi-region payment system. Explain the trade-offs and analyze failure modes step by step.",
]

router = RuleBasedRouter()

for prompt in PROMPTS:
    d = router.route(prompt)
    c = d.config
    print(f"{prompt[:60]!r}")
    print(f"  -> {c.model} | effort={c.effort} | thinking={c.thinking} | tools={c.tools}")
    print(f"     difficulty={d.difficulty:.2f} reasons={d.reasons}\n")

if "--send" in sys.argv:
    import anthropic

    client = anthropic.Anthropic()
    prompt = PROMPTS[0]
    response = client.messages.create(**to_messages_kwargs(router.route(prompt), prompt))
    print(response.content[-1].text)
