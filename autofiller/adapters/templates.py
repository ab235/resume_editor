"""Common field templates shared between adapters."""

from __future__ import annotations

from typing import List, Sequence

from ..questions import question_by_slug
from ..types import FieldTemplate, LocatorStrategy


def _template(slug: str, **kwargs) -> FieldTemplate:
    question = question_by_slug(slug)
    if question is None:
        raise KeyError(f"Unknown question slug '{slug}'")
    return FieldTemplate(slug=slug, prompt=question.prompt, **kwargs)


def common_field_templates() -> Sequence[FieldTemplate]:
    """Return templates based on label keywords suitable for most sites."""

    return [
        _template(
            "personal.full_name",
            strategies=[
                LocatorStrategy(label_keywords=("full", "legal", "name")),
                LocatorStrategy(label_keywords=("full", "name")),
            ],
        ),
        _template(
            "personal.first_name",
            strategies=[LocatorStrategy(label_keywords=("first", "name"))],
        ),
        _template(
            "personal.last_name",
            strategies=[LocatorStrategy(label_keywords=("last", "name"))],
        ),
        _template(
            "contact.email",
            strategies=[
                LocatorStrategy(label_keywords=("email",)),
                LocatorStrategy(placeholder_keywords=("email",)),
            ],
        ),
        _template(
            "contact.phone",
            strategies=[
                LocatorStrategy(label_keywords=("phone",)),
                LocatorStrategy(placeholder_keywords=("phone",)),
                LocatorStrategy(selector="#phoneNumber--phoneNumber"),
            ],
        ),
        _template(
            "address.line1",
            strategies=[
                LocatorStrategy(selector="#address--addressLine1"),
                LocatorStrategy(label_keywords=("address", "line")),
            ],
        ),
        _template(
            "address.city",
            strategies=[
                LocatorStrategy(selector="#address--city"),
                LocatorStrategy(label_keywords=("city",)),
            ],
        ),
        _template(
            "address.state",
            strategies=[
                LocatorStrategy(selector="#address--countryRegion"),
                LocatorStrategy(label_keywords=("state",)),
            ],
        ),
        _template(
            "address.postal_code",
            strategies=[
                LocatorStrategy(selector="#address--postalCode"),
                LocatorStrategy(label_keywords=("postal",)),
                LocatorStrategy(label_keywords=("zip",)),
            ],
        ),
        _template(
            "links.linkedin",
            strategies=[LocatorStrategy(label_keywords=("linkedin",))],
        ),
        _template(
            "links.portfolio",
            strategies=[LocatorStrategy(label_keywords=("portfolio",))],
        ),
        _template(
            "eligibility.over_18",
            input_type="checkbox",
            strategies=[LocatorStrategy(label_keywords=("18", "age"))],
        ),
        _template(
            "eligibility.authorized_to_work",
            input_type="checkbox",
            strategies=[LocatorStrategy(label_keywords=("authorized", "work"))],
        ),
        _template(
            "eligibility.requires_visa",
            input_type="checkbox",
            strategies=[LocatorStrategy(label_keywords=("visa", "sponsorship"))],
        ),
        _template(
            "eligibility.convicted_felon",
            input_type="checkbox",
            strategies=[LocatorStrategy(label_keywords=("convicted", "felony"))],
        ),
        _template(
            "experience.total_years",
            input_type="number",
            strategies=[
                LocatorStrategy(label_keywords=("total", "experience")),
                LocatorStrategy(label_keywords=("professional", "experience")),
            ],
        ),
        _template(
            "experience.relevant_years",
            input_type="number",
            strategies=[LocatorStrategy(label_keywords=("relevant", "experience"))],
        ),
        _template(
            "experience.current_title",
            strategies=[LocatorStrategy(label_keywords=("current", "title"))],
        ),
        _template(
            "experience.current_company",
            strategies=[LocatorStrategy(label_keywords=("current", "company"))],
        ),
        _template(
            "compensation.salary_expectation",
            strategies=[
                LocatorStrategy(label_keywords=("salary", "expectation")),
                LocatorStrategy(label_keywords=("desired", "salary")),
            ],
        ),
        _template(
            "education.highest_level",
            strategies=[
                LocatorStrategy(label_keywords=("highest", "education")),
                LocatorStrategy(label_keywords=("education", "level")),
            ],
        ),
        _template(
            "education.school_name",
            strategies=[LocatorStrategy(label_keywords=("school",))],
        ),
        _template(
            "demographics.gender",
            strategies=[LocatorStrategy(label_keywords=("gender",))],
        ),
        _template(
            "demographics.veteran_status",
            strategies=[LocatorStrategy(label_keywords=("veteran",))],
        ),
        _template(
            "demographics.disability_status",
            strategies=[LocatorStrategy(label_keywords=("disability",))],
        ),
        _template(
            "availability.start_date",
            strategies=[LocatorStrategy(label_keywords=("start", "date"))],
        ),
        _template(
            "custom.cover_letter",
            input_type="textarea",
            strategies=[LocatorStrategy(label_keywords=("cover", "letter"))],
        ),
    ]
