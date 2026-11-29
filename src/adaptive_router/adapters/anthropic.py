"""Turn a routing decision into Claude Messages API arguments.

Targets the Claude 5.5 generation: thinking is adaptive and its depth is
controlled with ``output_config.effort``. When the decision has
``thinking=False`` the ``thinking`` field is simply omitted and effort is kept
low, which is the supported way to minimise thinking on these models.

Effort levels above ``high`` are not available on every model; pass
``max_effort`` to clamp them for older models.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Union

from ..config import EFFORT_LEVELS
from ..decision import RoutingDecision

Messages = List[Dict[str, Any]]


def _clamp_effort(effort: str, max_effort: Optional[str]) -> str:
    if max_effort is None:
        return effort
    return EFFORT_LEVELS[min(EFFORT_LEVELS.index(effort), EFFORT_LEVELS.index(max_effort))]


def to_messages_kwargs(
    decision: RoutingDecision,
    prompt_or_messages: Union[str, Messages],
    tool_definitions: Optional[Mapping[str, dict]] = None,
    max_effort: Optional[str] = None,
) -> Dict[str, Any]:
    """Build keyword arguments for ``client.messages.create(**kwargs)``.

    ``tool_definitions`` maps router tool names (e.g. ``"web_search"``) to the
    provider tool definitions you want sent. Tools chosen by the router that
    have no definition are skipped.
    """
    cfg = decision.config
    if isinstance(prompt_or_messages, str):
        messages: Messages = [{"role": "user", "content": prompt_or_messages}]
    else:
        messages = list(prompt_or_messages)

    kwargs: Dict[str, Any] = {
        "model": cfg.model,
        "max_tokens": cfg.max_tokens,
        "messages": messages,
        "output_config": {"effort": _clamp_effort(cfg.effort, max_effort)},
    }
    if cfg.thinking:
        kwargs["thinking"] = {"type": "adaptive"}

    defs = tool_definitions or {}
    tools = [defs[name] for name in cfg.tools if name in defs]
    if tools:
        kwargs["tools"] = tools
    return kwargs


def route_and_create(client: Any, router: Any, prompt: str, **adapter_kwargs: Any) -> Any:
    """Route ``prompt`` and send it with an ``anthropic.Anthropic`` client."""
    decision = router.route(prompt)
    return client.messages.create(**to_messages_kwargs(decision, prompt, **adapter_kwargs))
