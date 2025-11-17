"""Profile loading and helper utilities."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, Sequence

from .questions import QUESTION_INDEX, question_by_slug


def _deep_get(data: Dict[str, Any], path: Sequence[str]) -> Any:
    current = data
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def _deep_set(data: Dict[str, Any], path: Sequence[str], value: Any) -> None:
    current = data
    for key in path[:-1]:
        if key not in current or not isinstance(current[key], dict):
            current[key] = {}
        current = current[key]
    current[path[-1]] = value


def _coerce_value(value: Any, answer_type: str) -> Any:
    if value is None:
        return None
    if answer_type == "bool":
        if isinstance(value, bool):
            return value
        text = str(value).strip().lower()
        if text in {"true", "yes", "y", "1"}:
            return True
        if text in {"false", "no", "n", "0"}:
            return False
        raise ValueError(f"Cannot coerce '{value}' to boolean")
    if answer_type == "int":
        if isinstance(value, int):
            return value
        return int(value)
    if answer_type == "float":
        if isinstance(value, (int, float)):
            return float(value)
        return float(value)
    return value


@dataclass
class Profile:
    """Represents a user's answer profile."""

    data: Dict[str, Any]
    source_path: Path | None = None

    @classmethod
    def from_file(cls, path: str | Path) -> "Profile":
        profile_path = Path(path)
        with profile_path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        return cls(data=data, source_path=profile_path)

    def save(self, path: str | Path | None = None) -> None:
        target = Path(path) if path else self.source_path
        if target is None:
            raise ValueError("Profile has no target path for saving")
        with target.open("w", encoding="utf-8") as handle:
            json.dump(self.data, handle, indent=2)

    def get_answer(self, slug: str) -> Any:
        question = question_by_slug(slug)
        if question is None:
            return None
        return _deep_get(self.data, question.path)

    def set_answer(self, slug: str, value: Any) -> None:
        question = question_by_slug(slug)
        if question is None:
            raise KeyError(f"Unknown question slug '{slug}'")
        coerced = _coerce_value(value, question.answer_type)
        _deep_set(self.data, question.path, coerced)

    def missing_answers(self, slugs: Iterable[str]) -> Sequence[str]:
        missing: list[str] = []
        for slug in slugs:
            if question_by_slug(slug) is None:
                continue
            if self.get_answer(slug) in (None, ""):
                missing.append(slug)
        return missing

