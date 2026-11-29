"""The output of a router."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import List

from .config import RouteConfig
from .features import PromptFeatures


@dataclass
class RoutingDecision:
    config: RouteConfig
    difficulty: float  # 0.0 (trivial) .. 1.0 (very hard)
    strategy: str
    features: PromptFeatures
    reasons: List[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "strategy": self.strategy,
            "difficulty": round(self.difficulty, 3),
            "config": asdict(self.config),
            "features": self.features.as_dict(),
            "reasons": list(self.reasons),
        }
