"""Baseline: always use the same configuration (what most apps do today)."""

from __future__ import annotations

from typing import Optional, Sequence

from ..config import ModelCatalog, RouteConfig
from ..decision import RoutingDecision
from ..features import extract_features
from .base import Router


class FixedRouter(Router):
    name = "fixed"

    def __init__(
        self,
        tier: str = "large",
        effort: str = "high",
        thinking: bool = True,
        tools: Optional[Sequence[str]] = None,
        max_tokens: int = 16000,
        catalog: Optional[ModelCatalog] = None,
    ) -> None:
        self.catalog = catalog or ModelCatalog.claude_default()
        self._config = RouteConfig(
            model=self.catalog.for_tier(tier).name,
            tier=tier,
            effort=effort,
            thinking=thinking,
            tools=list(tools or []),
            max_tokens=max_tokens,
        )

    def route(self, prompt: str) -> RoutingDecision:
        cfg = RouteConfig(**{**self._config.__dict__, "tools": list(self._config.tools)})
        return RoutingDecision(
            config=cfg,
            difficulty=1.0,
            strategy=self.name,
            features=extract_features(prompt),
            reasons=["fixed configuration"],
        )
