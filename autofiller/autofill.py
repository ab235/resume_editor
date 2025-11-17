"""High-level orchestration for autofilling an application."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Iterable, List

from playwright.async_api import async_playwright

from .adapter_registry import AdapterRegistry
from .profile import Profile
from .types import FieldResult


@dataclass
class AutofillReport:
    adapter_name: str
    results: List[FieldResult]

    def filled(self) -> List[FieldResult]:
        return [result for result in self.results if result.status == "filled"]

    def missing_answers(self) -> List[FieldResult]:
        return [result for result in self.results if result.status == "missing_answer"]

    def unresolved(self) -> List[FieldResult]:
        return [result for result in self.results if result.status in {"field_not_found", "error"}]


class AutofillRunner:
    """Handles launching the browser, selecting adapters, and interacting with the user."""

    def __init__(
        self,
        headless: bool = True,
        registry: AdapterRegistry | None = None,
    ) -> None:
        self.headless = headless
        self.registry = registry or AdapterRegistry()

    async def run(
        self,
        url: str,
        profile: Profile,
        *,
        auto_submit: bool = False,
    ) -> AutofillReport:
        adapter = self.registry.pick(url)
        print(f"[autofill] Using adapter: {adapter.name}")
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=self.headless)
            page = await browser.new_page()
            print(f"[autofill] Opening {url}")
            await page.goto(url)

            results = await adapter.fill_fields(page, profile)
            self._print_results(results, when="initial pass")

            while self._prompt_for_missing_answers(results, profile):
                print("[autofill] Re-running fill after capturing new answers...")
                results = await adapter.fill_fields(page, profile)
                self._print_results(results, when="re-run")

            outstanding = [r for r in results if r.status != "filled"]
            if outstanding:
                print("\nOutstanding items:")
                for item in outstanding:
                    print(f" - {item.prompt} [{item.status}] -> {item.details or ''}")
                print("Fill these manually in the browser before submission.")

            if auto_submit or self._confirm("Submit the application now? [y/N]: "):
                submitted = await adapter.submit(page)
                if submitted:
                    print("[autofill] Submit action triggered.")
                else:
                    print("[autofill] Could not find a submit button automatically.")
            else:
                print("[autofill] Submission skipped.")

            if profile.source_path:
                profile.save()
                print(f"[autofill] Profile saved to {profile.source_path}")

            await browser.close()
        return AutofillReport(adapter.name, results)

    def _print_results(self, results: Iterable[FieldResult], *, when: str) -> None:
        print(f"\n[autofill] Results for {when}:")
        for result in results:
            line = f" - {result.prompt}: {result.status}"
            if result.details:
                line += f" ({result.details})"
            print(line)

    def _prompt_for_missing_answers(self, results: List[FieldResult], profile: Profile) -> bool:
        updated = False
        for result in results:
            if result.status != "missing_answer":
                continue
            response = input(f"Answer needed for '{result.prompt}' (leave blank to skip): ").strip()
            if not response:
                continue
            profile.set_answer(result.slug, response)
            updated = True
        return updated

    def _confirm(self, prompt: str) -> bool:
        response = input(prompt).strip().lower()
        return response in {"y", "yes"}


def run_sync(
    url: str,
    profile: Profile,
    *,
    headless: bool,
    auto_submit: bool = False,
) -> AutofillReport:
    """Convenience wrapper for synchronous callers."""

    runner = AutofillRunner(headless=headless)
    return asyncio.run(runner.run(url, profile, auto_submit=auto_submit))
