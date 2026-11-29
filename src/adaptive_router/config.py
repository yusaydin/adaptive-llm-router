"""Configuration types: what a routing decision can choose between."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

EFFORT_LEVELS: Tuple[str, ...] = ("low", "medium", "high", "xhigh", "max")
TIERS: Tuple[str, ...] = ("small", "medium", "large")


@dataclass(frozen=True)
class ModelSpec:
    """A model the router may pick.

    ``relative_cost`` is a unitless weight used for cost estimates in
    benchmarks (small = 1.0). Replace it with real per-token prices for
    your provider if you want absolute numbers.
    """

    name: str
    tier: str
    relative_cost: float

    def __post_init__(self) -> None:
        if self.tier not in TIERS:
            raise ValueError(f"tier must be one of {TIERS}, got {self.tier!r}")


@dataclass
class ModelCatalog:
    """Maps tiers (small / medium / large) to concrete model names."""

    models: Dict[str, ModelSpec]

    @classmethod
    def claude_default(cls) -> "ModelCatalog":
        return cls(
            {
                "small": ModelSpec("claude-haiku-5-5", "small", 1.0),
                "medium": ModelSpec("claude-sonnet-5-5", "medium", 3.0),
                "large": ModelSpec("claude-opus-5-5", "large", 5.0),
            }
        )

    def for_tier(self, tier: str) -> ModelSpec:
        try:
            return self.models[tier]
        except KeyError:
            raise KeyError(f"no model configured for tier {tier!r}") from None


@dataclass(frozen=True)
class ToolSpec:
    """A tool the router may enable, with keywords that suggest it is needed."""

    name: str
    triggers: Tuple[str, ...] = ()
    definition: Optional[dict] = None  # provider-specific tool definition


@dataclass
class RouteConfig:
    """The full configuration chosen for one request."""

    model: str
    tier: str
    effort: str
    thinking: bool
    tools: List[str] = field(default_factory=list)
    max_tokens: int = 4096

    def __post_init__(self) -> None:
        if self.effort not in EFFORT_LEVELS:
            raise ValueError(f"effort must be one of {EFFORT_LEVELS}, got {self.effort!r}")
        if self.tier not in TIERS:
            raise ValueError(f"tier must be one of {TIERS}, got {self.tier!r}")
