from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from .dates import Window, anniversary_window, days_until, easter_window, fixed_window, month_day

MONTHS_EN = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
MONTHS_FR = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre")
REGISTRY_PATH = Path(__file__).with_name("events.json")


@dataclass(frozen=True)
class Release:
    repo: str
    tag: str
    name: str
    published: date
    url: str

    def to_dict(self) -> dict[str, str]:
        return {"repo": self.repo, "tag": self.tag, "name": self.name, "published": self.published.isoformat(), "url": self.url}

    @staticmethod
    def from_dict(data: dict[str, Any]) -> Release:
        return Release(data["repo"], data["tag"], data["name"], date.fromisoformat(data["published"]), data["url"])


@dataclass(frozen=True)
class Repo:
    name: str
    url: str
    description: str
    stars: int
    latest: Release | None

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "url": self.url, "description": self.description, "stars": self.stars, "latest": self.latest.to_dict() if self.latest else None}

    @staticmethod
    def from_dict(data: dict[str, Any]) -> Repo:
        latest = data.get("latest")
        return Repo(data["name"], data["url"], data.get("description", ""), int(data.get("stars", 0)), Release.from_dict(latest) if latest else None)


@dataclass(frozen=True)
class Snapshot:
    repos: tuple[Repo, ...] = ()
    releases: tuple[Release, ...] = ()
    first_commit: date | None = None
    activity: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "first_commit": self.first_commit.isoformat() if self.first_commit else None,
            "activity": dict(sorted(self.activity.items())),
            "repos": [repo.to_dict() for repo in self.repos],
            "releases": [release.to_dict() for release in self.releases],
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> Snapshot:
        first = data.get("first_commit")
        return Snapshot(
            tuple(Repo.from_dict(item) for item in data.get("repos", [])),
            tuple(Release.from_dict(item) for item in data.get("releases", [])),
            date.fromisoformat(first) if first else None,
            {str(key): int(value) for key, value in data.get("activity", {}).items()},
        )

    def recent_releases(self, day: date, window: int) -> list[Release]:
        fresh = [release for release in self.releases if 0 <= (day - release.published).days < window]
        return sorted(fresh, key=lambda release: (release.published, release.repo, release.tag), reverse=True)

    def monthly_releases(self, year: int, until: date | None = None) -> list[int]:
        counts = [0] * 12
        for release in self.releases:
            if release.published.year == year and (until is None or release.published <= until):
                counts[release.published.month - 1] += 1
        return counts

    def monthly_commits(self, year: int) -> list[int]:
        return [self.activity.get(f"{year}-{month:02d}", 0) for month in range(1, 13)]


@dataclass(frozen=True)
class Match:
    event: dict[str, Any]
    window: Window
    values: dict[str, str] = field(default_factory=dict)

    @property
    def id(self) -> str:
        return str(self.event["id"])

    @property
    def priority(self) -> int:
        return int(self.event.get("priority", 0))

    def text(self, template: str) -> str:
        return template.format_map(Placeholders(self.values))


class Placeholders(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def load_registry(path: Path = REGISTRY_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def date_en(day: date) -> str:
    return f"{MONTHS_EN[day.month - 1]} {day.day}, {day.year}"


def date_fr(day: date) -> str:
    return f"{'1er' if day.day == 1 else day.day} {MONTHS_FR[day.month - 1]} {day.year}"


def ordinal(value: int) -> str:
    suffix = "th" if 10 <= value % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(value % 10, "th")
    return f"{value}{suffix}"


def rule_window(event: dict[str, Any], day: date, snapshot: Snapshot) -> tuple[Window, dict[str, str]] | None:
    rule = event["rule"]
    kind = rule["type"]
    if kind == "always":
        return Window(day, day), {}
    if kind == "fixed":
        window = fixed_window(rule["start"], rule["end"], day)
        return (window, {}) if window else None
    if kind == "easter":
        window = easter_window(int(rule.get("offset", 0)), int(rule.get("length", 1)), day)
        return (window, {}) if window else None
    if kind == "table":
        length = int(rule.get("length", 1))
        for year in (day.year - 1, day.year):
            entry = rule["dates"].get(str(year))
            if not entry:
                continue
            start = month_day(entry["date"], year)
            window = Window(start, start + timedelta(days=length - 1))
            if window.contains(day):
                label = str(entry.get("label", ""))
                return window, {"label": label, "label_fr": str(event.get("labels_fr", {}).get(label, label))}
        return None
    if kind == "anniversary":
        origin = snapshot.first_commit or date.fromisoformat(rule["fallback"])
        found = anniversary_window(origin, int(rule.get("length", 1)), day)
        if not found:
            return None
        window, years = found
        return window, {
            "years": str(years),
            "years_word": "year" if years == 1 else "years",
            "years_word_fr": "an" if years == 1 else "ans",
            "ordinal": ordinal(years),
            "origin": date_en(origin),
            "origin_fr": date_fr(origin),
        }
    if kind == "release":
        span = int(rule.get("window", 7))
        fresh = snapshot.recent_releases(day, span)
        if not fresh:
            return None
        newest = fresh[0]
        window = Window(newest.published, newest.published + timedelta(days=span - 1))
        return window, {
            "release_name": newest.name,
            "release_tag": newest.tag,
            "release_repo": newest.repo,
            "release_url": newest.url,
            "release_date": date_en(newest.published),
            "release_date_fr": date_fr(newest.published),
        }
    raise ValueError(f"unknown rule type: {kind}")


def countdown(event: dict[str, Any], window: Window, day: date) -> str:
    spec = event.get("countdown")
    if not spec:
        return ""
    remaining = days_until(window, spec["target"], day)
    if remaining > 1:
        return str(spec["before"]).replace("{n}", str(remaining))
    if remaining == 1:
        return str(spec["eve"])
    if remaining == 0:
        return str(spec["day"])
    return str(spec["after"])


def match_event(event: dict[str, Any], day: date, snapshot: Snapshot) -> Match | None:
    found = rule_window(event, day, snapshot)
    if not found:
        return None
    window, extra = found
    values = {
        "year": str(window.end.year),
        "today": date_en(day),
        "today_fr": date_fr(day),
        "release_count": str(sum(snapshot.monthly_releases(window.end.year, day))),
        "commit_count": f"{sum(snapshot.monthly_commits(window.end.year)):,}",
        **extra,
    }
    match = Match(event, window, values)
    values["countdown"] = match.text(countdown(event, window, day))
    return match


def active_events(registry: dict[str, Any], day: date, snapshot: Snapshot) -> list[Match]:
    found = [match for event in registry["events"] if (match := match_event(event, day, snapshot))]
    return sorted(found, key=lambda match: (-match.priority, match.window.length, match.id))


def select_event(registry: dict[str, Any], day: date, snapshot: Snapshot) -> Match:
    found = active_events(registry, day, snapshot)
    if found:
        return found[0]
    fallback = match_event(registry["default"], day, snapshot)
    assert fallback is not None
    return fallback
