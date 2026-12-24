from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from functools import cache
from pathlib import Path
from typing import Any

from .common import first
from .dates import Window, days_until
from .rules import ReleaseRule, Rule, parse_rule
from .snapshot import Snapshot
from .theme import Palette
from .wording import date_en, date_fr

REGISTRY_PATH = Path(__file__).with_name("events.json")

Spec = Mapping[str, Any]


class Placeholders(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def fill(template: str, values: Mapping[str, str]) -> str:
    return template.format_map(Placeholders(values))


@dataclass(frozen=True, slots=True)
class Banner:
    eyebrow: str
    title: str
    subtitle: str

    @classmethod
    def from_dict(cls, data: Spec) -> Banner:
        return cls(
            eyebrow=data["eyebrow"],
            title=data["title"],
            subtitle=data["subtitle"],
        )

    def filled(self, values: Mapping[str, str]) -> Banner:
        return Banner(
            eyebrow=fill(self.eyebrow, values),
            title=fill(self.title, values),
            subtitle=fill(self.subtitle, values),
        )


@dataclass(frozen=True, slots=True)
class Copy:
    en: str = ""
    fr: str = ""

    @classmethod
    def from_dict(cls, data: Spec) -> Copy:
        return cls(en=str(data.get("en", "")), fr=str(data.get("fr", "")))


@dataclass(frozen=True, slots=True)
class Countdown:
    target: str
    before: str
    eve: str
    day: str
    after: str

    @classmethod
    def from_dict(cls, data: Spec) -> Countdown:
        return cls(
            target=data["target"],
            before=str(data["before"]),
            eve=str(data["eve"]),
            day=str(data["day"]),
            after=str(data["after"]),
        )

    def phrase(self, remaining: int) -> str:
        if remaining > 1:
            return self.before.replace("{n}", str(remaining))

        return {1: self.eve, 0: self.day}.get(remaining, self.after)


@dataclass(frozen=True, slots=True)
class Event:
    id: str
    art: str
    priority: int
    rule: Rule
    banner: Banner
    copy: Copy
    palettes: Mapping[str, Palette]
    countdown: Countdown | None = None

    @classmethod
    def from_dict(cls, data: Spec) -> Event:
        countdown = data.get("countdown")

        return cls(
            id=str(data["id"]),
            art=str(data["art"]),
            priority=int(data.get("priority", 0)),
            rule=parse_rule(data),
            banner=Banner.from_dict(data["banner"]),
            copy=Copy.from_dict(data.get("copy", {})),
            palettes=Palette.modes(data["palette"]),
            countdown=Countdown.from_dict(countdown) if countdown else None,
        )

    def countdown_text(self, window: Window, day: date) -> str:
        if self.countdown is None:
            return ""

        remaining = days_until(window, self.countdown.target, day)
        return self.countdown.phrase(remaining)


@dataclass(frozen=True, slots=True)
class Match:
    event: Event
    window: Window
    values: Mapping[str, str] = field(default_factory=dict)

    @property
    def id(self) -> str:
        return self.event.id

    @property
    def priority(self) -> int:
        return self.event.priority

    @property
    def banner(self) -> Banner:
        return self.event.banner.filled(self.values)

    @property
    def rank(self) -> tuple[int, int, str]:
        return -self.priority, self.window.length, self.id

    def text(self, template: str) -> str:
        return fill(template, self.values)


def shared_values(window: Window, day: date, snapshot: Snapshot) -> dict[str, str]:
    year = window.end.year
    releases = sum(snapshot.monthly_releases(year, day))
    commits = sum(snapshot.monthly_commits(year))

    return {
        "year": str(year),
        "today": date_en(day),
        "today_fr": date_fr(day),
        "release_count": str(releases),
        "commit_count": f"{commits:,}",
    }


def match_event(event: Event, day: date, snapshot: Snapshot) -> Match | None:
    found = event.rule.resolve(day, snapshot)

    if found is None:
        return None

    window, extra = found
    values = {**shared_values(window, day, snapshot), **extra}
    values["countdown"] = fill(event.countdown_text(window, day), values)

    return Match(event=event, window=window, values=values)


@dataclass(frozen=True, slots=True)
class Registry:
    organization: str
    flagship: str
    default: Event
    events: tuple[Event, ...]
    history: tuple[str, ...] = ()
    descriptions: Mapping[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Spec) -> Registry:
        return cls(
            organization=str(data["organization"]),
            flagship=str(data["flagship"]),
            default=Event.from_dict(data["default"]),
            events=tuple(Event.from_dict(event) for event in data["events"]),
            history=tuple(data.get("history", [])),
            descriptions=dict(data.get("descriptions", {})),
        )

    def event(self, identifier: str) -> Event:
        found = first(self.events, lambda event: event.id == identifier)

        if found is None:
            raise KeyError(identifier)

        return found

    @property
    def release_window(self) -> int:
        spans = (event.rule.span for event in self.events if isinstance(event.rule, ReleaseRule))
        return next(spans, 7)

    def matches(self, day: date, snapshot: Snapshot) -> list[Match]:
        found = (match_event(event, day, snapshot) for event in self.events)
        return sorted((match for match in found if match), key=lambda match: match.rank)

    def select(self, day: date, snapshot: Snapshot) -> Match:
        found = self.matches(day, snapshot)

        if found:
            return found[0]

        fallback = match_event(self.default, day, snapshot)
        assert fallback is not None
        return fallback


@cache
def load_registry(path: Path = REGISTRY_PATH) -> Registry:
    data = json.loads(path.read_text(encoding="utf-8"))
    return Registry.from_dict(data)
