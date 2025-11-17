"""Adapter registry helper."""

from __future__ import annotations

from typing import Iterable, List

from .adapters import GenericAdapter, GreenhouseAdapter, WorkdayAdapter
from .adapters.base import SiteAdapter


def default_adapters() -> List[SiteAdapter]:
    return [WorkdayAdapter(), GreenhouseAdapter(), GenericAdapter()]


class AdapterRegistry:
    """Keeps track of adapter instances and chooses the best match."""

    def __init__(self, adapters: Iterable[SiteAdapter] | None = None) -> None:
        self.adapters = list(adapters) if adapters else default_adapters()

    def pick(self, url: str) -> SiteAdapter:
        for adapter in self.adapters:
            if adapter.domains and adapter.matches(url):
                return adapter
        return self.adapters[-1]

