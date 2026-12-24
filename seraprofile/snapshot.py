from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path
from typing import Any

from .common import merge

SNAPSHOT_PATH = Path(__file__).with_name("snapshot.json")


@dataclass(frozen=True, slots=True)
class Release:
    repo: str
    tag: str
    name: str
    published: date
    url: str

    @property
    def order(self) -> tuple[date, str, str]:
        return self.published, self.repo, self.tag

    def is_recent(self, day: date, window: int) -> bool:
        return 0 <= (day - self.published).days < window

    def to_dict(self) -> dict[str, str]:
        return {
            "repo": self.repo,
            "tag": self.tag,
            "name": self.name,
            "published": self.published.isoformat(),
            "url": self.url,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Release:
        return cls(
            repo=data["repo"],
            tag=data["tag"],
            name=data["name"],
            published=date.fromisoformat(data["published"]),
            url=data["url"],
        )


@dataclass(frozen=True, slots=True)
class Repo:
    name: str
    url: str
    description: str
    stars: int
    latest: Release | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "url": self.url,
            "description": self.description,
            "stars": self.stars,
            "latest": self.latest.to_dict() if self.latest else None,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Repo:
        latest = data.get("latest")

        return cls(
            name=data["name"],
            url=data["url"],
            description=data.get("description", ""),
            stars=int(data.get("stars", 0)),
            latest=Release.from_dict(latest) if latest else None,
        )


def newest_first(releases: list[Release]) -> list[Release]:
    return sorted(releases, key=lambda release: release.order, reverse=True)


@dataclass(frozen=True, slots=True)
class Snapshot:
    repos: tuple[Repo, ...] = ()
    releases: tuple[Release, ...] = ()
    first_commit: date | None = None
    activity: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        first = self.first_commit

        return {
            "first_commit": first.isoformat() if first else None,
            "activity": dict(sorted(self.activity.items())),
            "repos": [repo.to_dict() for repo in self.repos],
            "releases": [release.to_dict() for release in self.releases],
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Snapshot:
        first = data.get("first_commit")
        activity = data.get("activity", {})

        return cls(
            repos=tuple(Repo.from_dict(item) for item in data.get("repos", [])),
            releases=tuple(Release.from_dict(item) for item in data.get("releases", [])),
            first_commit=date.fromisoformat(first) if first else None,
            activity={str(month): int(count) for month, count in activity.items()},
        )

    def over(self, cached: Snapshot) -> Snapshot:
        activity = merge(
            cached.activity,
            self.activity,
            combine=max,
            missing=0,
        )

        return replace(
            self,
            first_commit=self.first_commit or cached.first_commit,
            activity=activity,
        )

    def recent_releases(self, day: date, window: int) -> list[Release]:
        fresh = [release for release in self.releases if release.is_recent(day, window)]

        return newest_first(fresh)

    def monthly_releases(self, year: int, until: date | None = None) -> list[int]:
        counts = [0] * 12

        for release in self.releases:
            published = release.published

            if published.year != year:
                continue

            if until is None or published <= until:
                counts[published.month - 1] += 1

        return counts

    def monthly_commits(self, year: int) -> list[int]:
        months = range(1, 13)
        return [self.activity.get(f"{year}-{month:02d}", 0) for month in months]


def load_snapshot(path: Path = SNAPSHOT_PATH) -> Snapshot:
    if not path.exists():
        return Snapshot()

    data = json.loads(path.read_text(encoding="utf-8"))
    return Snapshot.from_dict(data)


def save_snapshot(snapshot: Snapshot, path: Path = SNAPSHOT_PATH) -> None:
    text = json.dumps(snapshot.to_dict(), indent=2, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")
