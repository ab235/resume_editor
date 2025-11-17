"""Definitions for the structured question set shared across adapters."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence


@dataclass(frozen=True)
class Question:
    """Represents a single common question within the resume/application schema."""

    slug: str
    prompt: str
    path: Sequence[str]
    answer_type: str = "text"  # text, bool, int, float, email, phone
    required: bool = False
    notes: str | None = None


def _build_questions() -> List[Question]:
    """Return the default list of questions for common application workflows."""

    return [
        Question("personal.first_name", "First name", ("personal_info", "first_name")),
        Question("personal.last_name", "Last name", ("personal_info", "last_name")),
        Question("personal.full_name", "Full legal name", ("personal_info", "full_name")),
        Question("contact.email", "Email address", ("contact", "email"), answer_type="email"),
        Question("contact.phone", "Primary phone number", ("contact", "phone"), answer_type="phone"),
        Question("address.line1", "Address line 1", ("address", "line1")),
        Question("address.city", "City", ("address", "city")),
        Question("address.state", "State / Region", ("address", "state")),
        Question("address.postal_code", "Postal/ZIP code", ("address", "postal_code")),
        Question(
            "eligibility.over_18",
            "Are you at least 18 years of age?",
            ("eligibility", "over_18"),
            answer_type="bool",
        ),
        Question(
            "eligibility.authorized_to_work",
            "Are you legally authorized to work in this country?",
            ("eligibility", "authorized_to_work"),
            answer_type="bool",
            required=True,
        ),
        Question(
            "eligibility.requires_visa",
            "Will you now or in the future require visa sponsorship?",
            ("eligibility", "requires_visa"),
            answer_type="bool",
        ),
        Question(
            "eligibility.convicted_felon",
            "Have you ever been convicted of a felony?",
            ("eligibility", "convicted_felon"),
            answer_type="bool",
        ),
        Question(
            "experience.total_years",
            "Total years of professional experience",
            ("experience", "total_years"),
            answer_type="int",
        ),
        Question(
            "experience.relevant_years",
            "Years of relevant experience",
            ("experience", "relevant_years"),
            answer_type="int",
        ),
        Question(
            "experience.current_title",
            "Current job title",
            ("experience", "current_title"),
        ),
        Question(
            "experience.current_company",
            "Current or most recent employer",
            ("experience", "current_company"),
        ),
        Question(
            "compensation.salary_expectation",
            "Desired salary (annual)",
            ("compensation", "salary_expectation"),
        ),
        Question(
            "compensation.hourly_expectation",
            "Desired hourly rate",
            ("compensation", "hourly_expectation"),
        ),
        Question(
            "education.highest_level",
            "Highest level of education completed",
            ("education", "highest_level"),
        ),
        Question(
            "education.school_name",
            "Most recent school name",
            ("education", "school_name"),
        ),
        Question(
            "demographics.gender",
            "Gender",
            ("demographics", "gender"),
        ),
        Question(
            "demographics.veteran_status",
            "Veteran status",
            ("demographics", "veteran_status"),
        ),
        Question(
            "demographics.disability_status",
            "Disability status",
            ("demographics", "disability_status"),
        ),
        Question(
            "links.linkedin",
            "LinkedIn profile URL",
            ("links", "linkedin"),
        ),
        Question(
            "links.portfolio",
            "Portfolio URL",
            ("links", "portfolio"),
        ),
        Question(
            "availability.start_date",
            "Earliest start date",
            ("availability", "start_date"),
        ),
        Question(
            "custom.cover_letter",
            "Short cover letter / introduction",
            ("custom", "cover_letter"),
            answer_type="textarea",
        ),
    ]


COMMON_QUESTIONS: List[Question] = _build_questions()
QUESTION_INDEX: Dict[str, Question] = {question.slug: question for question in COMMON_QUESTIONS}


def question_by_slug(slug: str) -> Question | None:
    """Return a question by slug if it exists."""

    return QUESTION_INDEX.get(slug)


def iter_questions(slugs: Iterable[str]) -> Iterable[Question]:
    """Yield loaded Question objects for the provided slugs."""

    for slug in slugs:
        question = question_by_slug(slug)
        if question is not None:
            yield question
