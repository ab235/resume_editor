"""Adapter tuned for Workday-hosted application flows."""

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


class WorkdayAdapter(SiteAdapter):
    name = "Workday"
    domains = ("workday", "myworkdayjobs", "wd5.myworkday")

    def build_field_templates(self) -> Sequence[FieldTemplate]:
        extras: Dict[str, Sequence[LocatorStrategy]] = {
            "personal.full_name": (
                LocatorStrategy(selector="[data-automation-id='legalNameSection_fullName'] input"),
            ),
            "personal.first_name": (
                LocatorStrategy(selector="[data-automation-id='legalNameSection_firstName'] input"),
            ),
            "personal.last_name": (
                LocatorStrategy(selector="[data-automation-id='legalNameSection_lastName'] input"),
            ),
            "contact.email": (
                LocatorStrategy(selector="[data-automation-id='email-address'] input"),
            ),
            "contact.phone": (
                LocatorStrategy(selector="[data-automation-id='phone-number'] input"),
                LocatorStrategy(selector="#phoneNumber--phoneNumber"),
            ),
            "address.line1": (
                LocatorStrategy(selector="#address--addressLine1"),
            ),
            "address.city": (
                LocatorStrategy(selector="#address--city"),
            ),
            "address.state": (
                LocatorStrategy(selector="#address--countryRegion"),
            ),
            "address.postal_code": (
                LocatorStrategy(selector="#address--postalCode"),
            ),
            "experience.total_years": (
                LocatorStrategy(selector="[data-automation-id='totalYearsOfExperience'] input"),
            ),
            "experience.relevant_years": (
                LocatorStrategy(selector="[data-automation-id='relevantYearsOfExperience'] input"),
            ),
            "eligibility.authorized_to_work": (
                LocatorStrategy(selector="[data-automation-id='areYouLegallyAuthorizedToWorkIn'] input"),
            ),
            "eligibility.requires_visa": (
                LocatorStrategy(selector="[data-automation-id='willYouNowOrInTheFuture'] input"),
            ),
            "eligibility.over_18": (
                LocatorStrategy(selector="[data-automation-id='areYou18YearsOrOlder'] input"),
            ),
        }
        return _augment_templates(extras)
