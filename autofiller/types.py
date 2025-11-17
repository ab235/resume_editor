"""Shared dataclasses for field mappings and autofill results."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Sequence


@dataclass(frozen=True)
class LocatorStrategy:
    """Defines how to find a given input field on a page."""

    selector: str | None = None
    label_keywords: Sequence[str] = field(default_factory=tuple)
    placeholder_keywords: Sequence[str] = field(default_factory=tuple)
    data_automation_id: str | None = None
    data_testid: str | None = None
    aria_label: str | None = None


@dataclass(frozen=True)
class FieldTemplate:
    """Mapping between a question slug and DOM strategies."""

    slug: str
    prompt: str
    input_type: Literal["text", "textarea", "checkbox", "select", "number", "date"] = "text"
    strategies: Sequence[LocatorStrategy] = field(default_factory=tuple)
    required: bool = False


@dataclass
class FieldResult:
    """Represents the outcome of attempting to fill a field."""

    slug: str
    prompt: str
    status: Literal["filled", "missing_answer", "field_not_found", "error"]
    details: str | None = None
