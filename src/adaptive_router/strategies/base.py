"""Common interface every routing strategy implements."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..decision import RoutingDecision


class Router(ABC):
    """A router maps a prompt to a :class:`RoutingDecision`."""

    name: str = "router"

    @abstractmethod
    def route(self, prompt: str) -> RoutingDecision:
        """Pick a configuration for ``prompt``."""

    def __call__(self, prompt: str) -> RoutingDecision:
        return self.route(prompt)
