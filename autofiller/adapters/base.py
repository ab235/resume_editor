"""Base adapter and shared DOM helpers."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import Iterable, List, Sequence
from urllib.parse import urlparse

from playwright.async_api import Locator, Page

from ..profile import Profile
from ..types import FieldResult, FieldTemplate, LocatorStrategy


class SiteAdapter(ABC):
    """Base class for all ATS-specific adapters."""

    name: str = "Base"
    domains: Sequence[str] = ()

    def matches(self, url: str) -> bool:
        netloc = urlparse(url).netloc
        return any(domain in netloc for domain in self.domains)

    @abstractmethod
    def build_field_templates(self) -> Sequence[FieldTemplate]:
        """Return the field templates supported by this adapter."""

    async def fill_fields(self, page: Page, profile: Profile) -> List[FieldResult]:
        results: List[FieldResult] = []
        for template in self.build_field_templates():
            answer = profile.get_answer(template.slug)
            if answer in (None, ""):
                results.append(
                    FieldResult(
                        slug=template.slug,
                        prompt=template.prompt,
                        status="missing_answer",
                        details="No answer in profile",
                    )
                )
                continue

            locator = await self._resolve_locator(page, template.strategies)
            if locator is None:
                results.append(
                    FieldResult(
                        slug=template.slug,
                        prompt=template.prompt,
                        status="field_not_found",
                        details="Could not locate matching input on the page",
                    )
                )
                continue

            try:
                await self._fill_locator(locator, template.input_type, answer)
                results.append(FieldResult(template.slug, template.prompt, "filled"))
            except Exception as exc:  # pragma: no cover - best effort logging
                results.append(
                    FieldResult(
                        slug=template.slug,
                        prompt=template.prompt,
                        status="error",
                        details=str(exc),
                    )
                )
        return results

    async def submit(self, page: Page) -> bool:
        """Attempt to submit the form by clicking the first submit/apply button."""

        button = page.get_by_role("button", name=re.compile("submit|apply|review", re.I))
        if await button.count():
            await button.first.click()
            return True
        await page.keyboard.press("End")
        secondary = page.locator("button[type='submit']")
        if await secondary.count():
            await secondary.first.click()
            return True
        return False

    async def _resolve_locator(
        self, page: Page, strategies: Sequence[LocatorStrategy]
    ) -> Locator | None:
        for strategy in strategies:
            locator = await self._locator_from_strategy(page, strategy)
            if locator is not None:
                return locator
        return None

    async def _locator_from_strategy(self, page: Page, strategy: LocatorStrategy) -> Locator | None:
        if strategy.selector:
            locator = page.locator(strategy.selector)
            if await locator.count():
                return locator.first
        if strategy.data_automation_id:
            locator = page.locator(f"[data-automation-id*='{strategy.data_automation_id}']")
            if await locator.count():
                return locator.first
        if strategy.data_testid:
            locator = page.locator(f"[data-test-id*='{strategy.data_testid}']")
            if await locator.count():
                return locator.first
        if strategy.aria_label:
            locator = page.get_by_label(strategy.aria_label, exact=False)
            if await locator.count():
                return locator.first
        if strategy.label_keywords:
            locator = await self._find_by_label_keywords(page, strategy.label_keywords)
            if locator is not None:
                return locator
        if strategy.placeholder_keywords:
            locator = await self._find_by_placeholder(page, strategy.placeholder_keywords)
            if locator is not None:
                return locator
        return None

    async def _find_by_label_keywords(
        self, page: Page, keywords: Sequence[str]
    ) -> Locator | None:
        lowered = [kw.lower() for kw in keywords]
        labels = page.locator("label")
        count = await labels.count()
        for index in range(count):
            label = labels.nth(index)
            text = (await label.inner_text()).strip().lower()
            if not all(keyword in text for keyword in lowered):
                continue
            associated = await label.get_attribute("for")
            if associated:
                target = page.locator(f"#{associated}")
                if await target.count():
                    return target.first
            nested = label.locator("input,textarea,select")
            if await nested.count():
                return nested.first
        return None

    async def _find_by_placeholder(
        self, page: Page, keywords: Sequence[str]
    ) -> Locator | None:
        lowered = [kw.lower() for kw in keywords]
        inputs = page.locator("input,textarea")
        count = await inputs.count()
        for index in range(count):
            input_field = inputs.nth(index)
            placeholder = await input_field.get_attribute("placeholder")
            if placeholder and all(kw in placeholder.lower() for kw in lowered):
                return input_field
        return None

    async def _fill_locator(self, locator: Locator, input_type: str, value) -> None:
        tag = (await locator.evaluate("node => node.tagName")).lower()
        if input_type == "checkbox" or tag == "input" and (
            (await locator.get_attribute("type")) or ""
        ).lower() == "checkbox":
            desired = bool(value)
            current = await locator.is_checked()
            if desired != current:
                await locator.click()
            return
        if tag == "select":
            await locator.select_option(str(value))
            return
        if input_type == "number":
            await locator.fill(str(value))
            return
        if input_type == "textarea" or tag == "textarea":
            await locator.fill(str(value))
            return
        await locator.fill(str(value))

