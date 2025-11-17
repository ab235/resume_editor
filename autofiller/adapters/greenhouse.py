"""Adapter for Greenhouse-hosted application forms."""

from __future__ import annotations

from typing import Dict, Sequence

from .base import SiteAdapter
from .templates import common_field_templates
from ..types import FieldTemplate, LocatorStrategy


def _augment_templates(extras: Dict[str, Sequence[LocatorStrategy]]) -> Sequence[FieldTemplate]:
    templates: list[FieldTemplate] = []
    for template in common_field_templates():
        override = extras.get(template.slug)
        if override:
            strategies = list(override) + list(template.strategies)
            templates.append(
                FieldTemplate(
                    slug=template.slug,
                    prompt=template.prompt,
                    input_type=template.input_type,
                    strategies=strategies,
                    required=template.required,
                )
            )
        else:
            templates.append(template)
    return templates


class GreenhouseAdapter(SiteAdapter):
    name = "Greenhouse"
    domains = ("greenhouse", "boards.greenhouse.io")

    def build_field_templates(self) -> Sequence[FieldTemplate]:
        extras: Dict[str, Sequence[LocatorStrategy]] = {
            "personal.first_name": (LocatorStrategy(selector="#first_name"),),
            "personal.last_name": (LocatorStrategy(selector="#last_name"),),
            "contact.email": (LocatorStrategy(selector="#email"),),
            "contact.phone": (LocatorStrategy(selector="#phone"),),
            "links.linkedin": (LocatorStrategy(selector="#urls\\[LinkedIn\\]"),),
            "links.portfolio": (LocatorStrategy(selector="#urls\\[Portfolio\\]"),),
            "experience.current_company": (LocatorStrategy(selector="#current_company"),),
            "experience.current_title": (LocatorStrategy(selector="#current_title"),),
            "compensation.salary_expectation": (
                LocatorStrategy(selector="#job_application_answers_attributes_0_text_value"),
            ),
        }
        return _augment_templates(extras)
