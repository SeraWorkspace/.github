from __future__ import annotations

import argparse
import sys
from collections.abc import Mapping
from datetime import date
from pathlib import Path
from typing import Any

from .dates import paris_today
from .github_api import fetch_snapshot
from .registry import Match, Registry, load_registry
from .render import banner_files, render_readme
from .snapshot import Snapshot, load_snapshot, save_snapshot

ROOT = Path(__file__).resolve().parent.parent

DESCRIPTION = "Render the SeraWorkspace organization profile for a given day."

OPTIONS: Mapping[str, Mapping[str, Any]] = {
    "--date": {
        "type": date.fromisoformat,
        "help": "render as if today were this date (YYYY-MM-DD, Europe/Paris)",
    },
    "--out": {
        "type": Path,
        "default": ROOT / "profile",
        "help": "output directory holding README.md and banners/",
    },
    "--offline": {
        "action": "store_true",
        "help": "skip the GitHub API and use the cached snapshot",
    },
    "--list": {
        "action": "store_true",
        "help": "print the events active on that day and exit",
    },
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="seraprofile", description=DESCRIPTION)

    for flag, options in OPTIONS.items():
        parser.add_argument(flag, **options)

    return parser


def refresh_snapshot(registry: Registry, offline: bool) -> Snapshot:
    cached = load_snapshot()

    if offline:
        return cached

    try:
        fresh = fetch_snapshot(
            organization=registry.organization,
            flagship=registry.flagship,
            history=list(registry.history),
        )
    except Exception as error:
        print(f"github api unavailable, using cached snapshot: {error}", file=sys.stderr)
        return cached

    merged = fresh.over(cached)
    save_snapshot(merged)
    return merged


def describe(match: Match) -> str:
    return f"{match.window.start} .. {match.window.end}"


def print_listing(matches: list[Match]) -> None:
    for match in matches:
        print(f"{match.id:22} priority={match.priority:<3} {describe(match)}")


def write_banners(directory: Path, files: Mapping[str, str]) -> None:
    directory.mkdir(parents=True, exist_ok=True)

    for stale in directory.glob("*.svg"):
        if stale.name not in files:
            stale.unlink()

    for name, content in files.items():
        (directory / name).write_text(content, encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    registry = load_registry()
    day: date = args.date or paris_today()
    snapshot = refresh_snapshot(registry, args.offline or args.list)

    if args.list:
        print_listing(registry.matches(day, snapshot))
        return 0

    match = registry.select(day, snapshot)
    files = banner_files(match=match, snapshot=snapshot)
    write_banners(args.out / "banners", files)

    readme = render_readme(
        match=match,
        snapshot=snapshot,
        day=day,
        registry=registry,
        files=files,
    )

    (args.out / "README.md").write_text(readme, encoding="utf-8", newline="\n")
    print(f"{day}: {match.id} ({describe(match)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
