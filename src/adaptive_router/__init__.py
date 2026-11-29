"""adaptive-llm-router: pick model, effort, thinking and tools per prompt."""

from .config import EFFORT_LEVELS, TIERS, ModelCatalog, ModelSpec, RouteConfig, ToolSpec
from .decision import RoutingDecision
from .features import PromptFeatures, extract_features
from .strategies import Band, FixedRouter, Router, RuleBasedRouter

__version__ = "0.1.0"

__all__ = [
    "EFFORT_LEVELS",
    "TIERS",
    "ModelCatalog",
    "ModelSpec",
    "RouteConfig",
    "ToolSpec",
    "RoutingDecision",
    "PromptFeatures",
    "extract_features",
    "Router",
    "RuleBasedRouter",
    "FixedRouter",
    "Band",
]
