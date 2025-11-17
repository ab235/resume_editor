"""Command-line entry point for the job application autofiller."""

from __future__ import annotations

import argparse
import asyncio

from autofiller.autofill import AutofillRunner
from autofiller.profile import Profile


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ATS application autofiller")
    parser.add_argument("url", help="Job application URL (Workday, Greenhouse, etc.)")
    parser.add_argument(
        "--profile",
        default="profiles/sample_profile.json",
        help="Path to the JSON profile containing your answers",
    )
    parser.add_argument(
        "--no-headless",
        action="store_true",
        help="Run the browser with a visible UI instead of headless mode",
    )
    parser.add_argument(
        "--auto-submit",
        action="store_true",
        help="Automatically click submit after autofill instead of prompting",
    )
    return parser


async def _run_async(args: argparse.Namespace) -> None:
    profile = Profile.from_file(args.profile)
    runner = AutofillRunner(headless=not args.no_headless)
    await runner.run(
        args.url,
        profile,
        auto_submit=args.auto_submit,
    )


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    asyncio.run(_run_async(args))


if __name__ == "__main__":
    main()
