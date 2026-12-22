from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .dates import paris_today
from .github_api import fetch_snapshot
from .registry import Snapshot, active_events, load_registry, select_event
from .render import banner_files, render_readme

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_PATH = Path(__file__).with_name("snapshot.json")


def load_snapshot() -> Snapshot:
    if SNAPSHOT_PATH.exists():
        return Snapshot.from_dict(json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8")))
    return Snapshot()


def refresh_snapshot(registry: dict[str, object], offline: bool) -> Snapshot:
    cached = load_snapshot()
    if offline:
        return cached
    try:
        fresh = fetch_snapshot(str(registry["organization"]), str(registry["flagship"]), list(registry.get("history", [])))
    except Exception as error:
        print(f"github api unavailable, using cached snapshot: {error}", file=sys.stderr)
        return cached
    activity = dict(cached.activity)
    for month, count in fresh.activity.items():
        activity[month] = max(count, activity.get(month, 0))
    fresh = Snapshot(fresh.repos, fresh.releases, fresh.first_commit or cached.first_commit, activity)
    SNAPSHOT_PATH.write_text(json.dumps(fresh.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return fresh


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="seraprofile", description="Render the SeraWorkspace organization profile for a given day.")
    parser.add_argument("--date", type=date.fromisoformat, help="render as if today were this date (YYYY-MM-DD, Europe/Paris)")
    parser.add_argument("--out", type=Path, default=ROOT / "profile", help="output directory holding README.md and banners/")
    parser.add_argument("--offline", action="store_true", help="skip the GitHub API and use the cached snapshot")
    parser.add_argument("--list", action="store_true", help="print the events active on that day and exit")
    args = parser.parse_args(argv)

    registry = load_registry()
    day: date = args.date or paris_today()
    snapshot = refresh_snapshot(registry, args.offline or args.list)

    if args.list:
        for match in active_events(registry, day, snapshot):
            print(f"{match.id:22} priority={match.priority:<3} {match.window.start} .. {match.window.end}")
        return 0

    match = select_event(registry, day, snapshot)
    files = banner_files(match, snapshot, day)
    banners = args.out / "banners"
    banners.mkdir(parents=True, exist_ok=True)
    for stale in banners.glob("*.svg"):
        if stale.name not in files:
            stale.unlink()
    for name, content in files.items():
        (banners / name).write_text(content, encoding="utf-8", newline="\n")
    (args.out / "README.md").write_text(render_readme(match, snapshot, day, registry, files), encoding="utf-8", newline="\n")
    print(f"{day}: {match.id} ({match.window.start} .. {match.window.end})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
