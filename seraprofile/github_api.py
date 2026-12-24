from __future__ import annotations

import json
import os
import re
import time
import urllib.request
from collections import Counter
from collections.abc import Mapping
from datetime import UTC, date, datetime, timedelta
from typing import Any

from .common import first, unique_by
from .snapshot import Release, Repo, Snapshot, newest_first

API = "https://api.github.com"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "seraworkspace-profile",
    "X-GitHub-Api-Version": "2022-11-28",
}

TOKENS = ("GITHUB_TOKEN", "GH_TOKEN")

LAST_PAGE = re.compile(r'<([^>]+)>;\s*rel="last"')

PAGING = {"size": 100, "pages": 10, "timeout": 30}

RETRY = {"attempts": 6, "pause": 2, "step": 2}

Item = Mapping[str, Any]


def auth_headers() -> dict[str, str]:
    headers = dict(HEADERS)
    token = first(os.environ.get(name) for name in TOKENS)

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers


def request(path: str) -> tuple[Any, dict[str, str]]:
    url = path if path.startswith("http") else f"{API}{path}"
    query = urllib.request.Request(url, headers=auth_headers())

    with urllib.request.urlopen(query, timeout=PAGING["timeout"]) as response:
        body = response.read().decode("utf-8")
        payload = json.loads(body) if body.strip() else None
        return payload, dict(response.headers.items())


def published_day(stamp: str) -> date:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()


def is_published(item: Item) -> bool:
    return not item.get("draft") and bool(item.get("published_at"))


def to_release(item: Item, label: str) -> Release:
    tag = str(item["tag_name"])

    return Release(
        repo=label,
        tag=tag,
        name=str(item.get("name") or tag),
        published=published_day(item["published_at"]),
        url=str(item["html_url"]),
    )


def repo_releases(full_name: str, label: str | None = None) -> list[Release]:
    owner = label or full_name.split("/")[1]
    size = PAGING["size"]
    found: list[Release] = []

    for page in range(1, PAGING["pages"] + 1):
        items, _ = request(f"/repos/{full_name}/releases?per_page={size}&page={page}")
        found.extend(to_release(item, owner) for item in items if is_published(item))

        if len(items) < size:
            break

    return found


def first_commit(full_name: str) -> date | None:
    items, headers = request(f"/repos/{full_name}/commits?per_page=1")
    link = headers.get("Link") or headers.get("link") or ""
    last = LAST_PAGE.search(link)

    if last:
        items, _ = request(last.group(1))

    if not items:
        return None

    return published_day(items[-1]["commit"]["author"]["date"])


def weekly_stats(full_name: str) -> list[Item]:
    for attempt in range(RETRY["attempts"]):
        weeks, _ = request(f"/repos/{full_name}/stats/commit_activity")

        if isinstance(weeks, list) and weeks:
            return weeks

        time.sleep(RETRY["pause"] + attempt * RETRY["step"])

    return []


def commit_activity(full_name: str) -> dict[str, int]:
    months: Counter[str] = Counter()

    for week in weekly_stats(full_name):
        start = datetime.fromtimestamp(int(week["week"]), UTC).date()

        for offset, count in enumerate(week.get("days", [])):
            if count:
                months[(start + timedelta(days=offset)).strftime("%Y-%m")] += int(count)

    return dict(months)


def is_listed(item: Item) -> bool:
    hidden = item.get("private") or item.get("archived")
    return not hidden and not item["name"].startswith(".")


def latest_release(releases: list[Release]) -> Release | None:
    stable = [release for release in releases if "-" not in release.tag]
    return next(iter(stable or releases), None)


def to_repo(item: Item, releases: list[Release]) -> Repo:
    return Repo(
        name=item["name"],
        url=item["html_url"],
        description=item.get("description") or "",
        stars=int(item.get("stargazers_count", 0)),
        latest=latest_release(releases),
    )


def fetch_snapshot(*, organization: str, flagship: str, history: list[str]) -> Snapshot:
    size = PAGING["size"]
    listing, _ = request(f"/orgs/{organization}/repos?type=public&per_page={size}&sort=full_name")
    repos: list[Repo] = []
    releases: list[Release] = []

    for item in filter(is_listed, listing):
        own = newest_first(repo_releases(item["full_name"]))
        releases.extend(own)
        repos.append(to_repo(item, own))

    flagship_name = flagship.split("/")[1]

    for legacy in history:
        releases.extend(repo_releases(legacy, flagship_name))

    repos.sort(key=lambda repo: (-repo.stars, repo.name.lower()))
    distinct = unique_by(releases, key=lambda release: (release.repo, release.tag))

    return Snapshot(
        repos=tuple(repos),
        releases=tuple(newest_first(list(distinct))),
        first_commit=first_commit(flagship),
        activity=commit_activity(flagship),
    )
