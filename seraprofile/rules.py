from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from .common import Inventory
from .dates import Window, anniversary_window, easter_window, fixed_window, month_day
from .snapshot import Snapshot
from .wording import date_en, date_fr, ordinal, year_word

Found = tuple[Window, dict[str, str]]
Spec = Mapping[str, Any]


class Rule(ABC):
    __slots__ = ()

    @classmethod
    @abstractmethod
    def parse(cls, event: Spec) -> Rule: ...

    @abstractmethod
    def resolve(self, day: date, snapshot: Snapshot) -> Found | None: ...


RULES: Inventory[type[Rule]] = Inventory()

rule = RULES.register


def parse_rule(event: Spec) -> Rule:
    kind = event["rule"]["type"]

    if kind not in RULES:
        raise ValueError(f"unknown rule type: {kind}")

    return RULES[kind].parse(event)


@rule("always")
@dataclass(frozen=True, slots=True)
class AlwaysRule(Rule):
    @classmethod
    def parse(cls, event: Spec) -> AlwaysRule:
        return cls()

    def resolve(self, day: date, snapshot: Snapshot) -> Found | None:
        return Window(day, day), {}


@rule("fixed")
@dataclass(frozen=True, slots=True)
class FixedRule(Rule):
    start: str
    end: str

    @classmethod
    def parse(cls, event: Spec) -> FixedRule:
        spec = event["rule"]
        return cls(start=spec["start"], end=spec["end"])

    def resolve(self, day: date, snapshot: Snapshot) -> Found | None:
        window = fixed_window(self.start, self.end, day)
        return (window, {}) if window else None


@rule("easter")
@dataclass(frozen=True, slots=True)
class EasterRule(Rule):
    offset: int = 0
    length: int = 1

    @classmethod
    def parse(cls, event: Spec) -> EasterRule:
        spec = event["rule"]

        return cls(
            offset=int(spec.get("offset", 0)),
            length=int(spec.get("length", 1)),
        )

    def resolve(self, day: date, snapshot: Snapshot) -> Found | None:
        window = easter_window(self.offset, self.length, day)
        return (window, {}) if window else None


@dataclass(frozen=True, slots=True)
class Entry:
    day: str
    label: str


@rule("table")
@dataclass(frozen=True, slots=True)
class TableRule(Rule):
    length: int = 1
    entries: Mapping[str, Entry] = field(default_factory=dict)
    labels: Mapping[str, str] = field(default_factory=dict)

    @classmethod
    def parse(cls, event: Spec) -> TableRule:
        spec = event["rule"]

        entries = {
            year: Entry(day=entry["date"], label=str(entry.get("label", "")))
            for year, entry in spec["dates"].items()
            if entry
        }

        return cls(
            length=int(spec.get("length", 1)),
            entries=entries,
            labels=dict(event.get("labels_fr", {})),
        )

    def resolve(self, day: date, snapshot: Snapshot) -> Found | None:
        for year in (day.year - 1, day.year):
            entry = self.entries.get(str(year))

            if entry is None:
                continue

            window = Window.starting(month_day(entry.day, year), days=self.length)

            if not window.contains(day):
                continue

            translated = str(self.labels.get(entry.label, entry.label))
            return window, {"label": entry.label, "label_fr": translated}

        return None


@rule("anniversary")
@dataclass(frozen=True, slots=True)
class AnniversaryRule(Rule):
    fallback: date
    length: int = 1

    @classmethod
    def parse(cls, event: Spec) -> AnniversaryRule:
        spec = event["rule"]

        return cls(
            fallback=date.fromisoformat(spec["fallback"]),
            length=int(spec.get("length", 1)),
        )

    def resolve(self, day: date, snapshot: Snapshot) -> Found | None:
        origin = snapshot.first_commit or self.fallback
        found = anniversary_window(origin, self.length, day)

        if found is None:
            return None

        window, years = found

        return window, {
            "years": str(years),
            "years_word": year_word(years),
            "years_word_fr": year_word(years, "fr"),
            "ordinal": ordinal(years),
            "origin": date_en(origin),
            "origin_fr": date_fr(origin),
        }


@rule("release")
@dataclass(frozen=True, slots=True)
class ReleaseRule(Rule):
    span: int = 7

    @classmethod
    def parse(cls, event: Spec) -> ReleaseRule:
        return cls(span=int(event["rule"].get("window", 7)))

    def resolve(self, day: date, snapshot: Snapshot) -> Found | None:
        fresh = snapshot.recent_releases(day, self.span)

        if not fresh:
            return None

        newest = fresh[0]
        window = Window.starting(newest.published, days=self.span)

        return window, {
            "release_name": newest.name,
            "release_tag": newest.tag,
            "release_repo": newest.repo,
            "release_url": newest.url,
            "release_date": date_en(newest.published),
            "release_date_fr": date_fr(newest.published),
        }
