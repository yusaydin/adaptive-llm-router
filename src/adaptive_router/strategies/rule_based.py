"""Rule-based router: a transparent heuristic baseline.

The router scores prompt difficulty from cheap features, maps the score to a
band (model tier, effort, thinking, token budget) and enables tools whose
trigger keywords appear in the prompt. Every step is recorded in
``RoutingDecision.reasons`` so decisions can be audited and compared against
learned routers.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

from ..config import ModelCatalog, RouteConfig, ToolSpec
from ..decision import RoutingDecision
from ..features import PromptFeatures, extract_features
from .base import Router


@dataclass(frozen=True)
class Band:
    """Configuration used when difficulty is below ``upper``."""

    upper: float
    tier: str
    effort: str
    thinking: bool
    max_tokens: int


DEFAULT_BANDS: Tuple[Band, ...] = (
    Band(0.15, "small", "low", False, 1024),
    Band(0.30, "medium", "low", False, 2048),
    Band(0.40, "medium", "medium", True, 4096),
    Band(0.75, "large", "high", True, 8192),
    Band(1.01, "large", "xhigh", True, 16000),
)

DEFAULT_TOOLS: Tuple[ToolSpec, ...] = (
    ToolSpec(
        "web_search",
        triggers=(
            "latest", "today", "current", "news", "price", "this week", "right now",
            "güncel", "bugün", "son dakika", "fiyat", "bu hafta", "şu an",
        ),
    ),
    ToolSpec(
        "code_execution",
        triggers=(
            "run this", "execute", "calculate", "plot", "chart", "csv", "dataset",
            "çalıştır", "hesapla", "grafik", "veri seti",
        ),
    ),
)


class RuleBasedRouter(Router):
    name = "rule_based"

    def __init__(
        self,
        catalog: Optional[ModelCatalog] = None,
        bands: Sequence[Band] = DEFAULT_BANDS,
        tools: Sequence[ToolSpec] = DEFAULT_TOOLS,
    ) -> None:
        if not bands:
            raise ValueError("at least one band is required")
        self.catalog = catalog or ModelCatalog.claude_default()
        self.bands = sorted(bands, key=lambda b: b.upper)
        self.tools = list(tools)

    # -- scoring -----------------------------------------------------------
    def score(self, f: PromptFeatures) -> Tuple[float, List[str]]:
        reasons: List[str] = []
        s = 0.05

        length_part = min(f.approx_tokens / 1500.0, 0.30)
        if length_part >= 0.05:
            reasons.append(f"long prompt (~{f.approx_tokens} tokens) +{length_part:.2f}")
        s += length_part

        if f.has_code:
            s += 0.20
            reasons.append("code detected +0.20")
        if f.has_math:
            s += 0.20
            reasons.append("math/proof detected +0.20")
        if f.reasoning_markers:
            part = min(0.12 * f.reasoning_markers, 0.50)
            s += part
            reasons.append(f"{f.reasoning_markers} reasoning marker(s) +{part:.2f}")
        if f.list_items >= 2:
            part = min(0.03 * f.list_items, 0.15)
            s += part
            reasons.append(f"{f.list_items} list items / sub-tasks +{part:.2f}")
        if f.question_count > 1:
            s += 0.05
            reasons.append("multiple questions +0.05")
        if f.looks_simple:
            s -= 0.30
            reasons.append("short greeting / lookup -0.30")

        return max(0.0, min(1.0, s)), reasons

    def _band(self, difficulty: float) -> Band:
        for band in self.bands:
            if difficulty < band.upper:
                return band
        return self.bands[-1]

    def _select_tools(self, prompt: str) -> List[str]:
        lowered = prompt.lower()
        return [t.name for t in self.tools if any(k in lowered for k in t.triggers)]

    # -- routing -----------------------------------------------------------
    def route(self, prompt: str) -> RoutingDecision:
        features = extract_features(prompt)
        difficulty, reasons = self.score(features)
        band = self._band(difficulty)
        tools = self._select_tools(prompt)
        if tools:
            reasons.append("tools enabled: " + ", ".join(tools))

        config = RouteConfig(
            model=self.catalog.for_tier(band.tier).name,
            tier=band.tier,
            effort=band.effort,
            thinking=band.thinking,
            tools=tools,
            max_tokens=band.max_tokens,
        )
        return RoutingDecision(
            config=config,
            difficulty=difficulty,
            strategy=self.name,
            features=features,
            reasons=reasons,
        )
