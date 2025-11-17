"""Fallback adapter relying on keyword heuristics."""

from __future__ import annotations

from typing import Sequence

from .base import SiteAdapter
from .templates import common_field_templates
from ..types import FieldTemplate


class GenericAdapter(SiteAdapter):
    name = "Generic"
    domains: Sequence[str] = ()

    def matches(self, url: str) -> bool:  # type: ignore[override]
        return True

    def build_field_templates(self) -> Sequence[FieldTemplate]:
        return list(common_field_templates())
