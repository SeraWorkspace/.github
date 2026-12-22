from __future__ import annotations

import json
import os
import re
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone
from typing import Any

from .registry import Release, Repo, Snapshot

API = "https://api.github.com"
LAST_PAGE = re.compile(r'<([^>]+)>;\s*rel="last"')


def request(path: str) -> tuple[Any, dict[str, str]]:
    url = path if path.startswith("http") else f"{API}{path}"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "seraworkspace-profile", "X-GitHub-Api-Version": "2022-11-28"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        body = response.read().decode("utf-8")
        return (json.loads(body) if body.strip() else None), dict(response.headers.items())


def published_day(stamp: str) -> date:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()


def repo_releases(full_name: str, label: str | None = None) -> list[Release]:
    found: list[Release] = []
    page = 1
    while page <= 10:
        items, _ = request(f"/repos/{full_name}/releases?per_page=100&page={page}")
        for item in items:
            if item.get("draft") or not item.get("published_at"):
                continue
            tag = str(item["tag_name"])
            found.append(Release(label or full_name.split("/")[1], tag, str(item.get("name") or tag), published_day(item["published_at"]), str(item["html_url"])))
        if len(items) < 100:
            break
        page += 1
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


def commit_activity(full_name: str) -> dict[str, int]:
    for attempt in range(6):
        weeks, _ = request(f"/repos/{full_name}/stats/commit_activity")
        if isinstance(weeks, list) and weeks:
            break
        time.sleep(2 + attempt * 2)
    else:
        return {}
    months: dict[str, int] = {}
    for week in weeks:
        start = datetime.fromtimestamp(int(week["week"]), timezone.utc).date()
        for offset, count in enumerate(week.get("days", [])):
            if count:
                key = (start + timedelta(days=offset)).strftime("%Y-%m")
                months[key] = months.get(key, 0) + int(count)
    return months


def fetch_snapshot(organization: str, flagship: str, history: list[str]) -> Snapshot:
    listing, _ = request(f"/orgs/{organization}/repos?type=public&per_page=100&sort=full_name")
    repos: list[Repo] = []
    releases: list[Release] = []
    for item in listing:
        if item.get("private") or item.get("archived") or item["name"].startswith("."):
            continue
        own = sorted(repo_releases(item["full_name"]), key=lambda release: (release.published, release.tag), reverse=True)
        stable = [release for release in own if "-" not in release.tag]
        releases.extend(own)
        latest = (stable or own or [None])[0]
        repos.append(Repo(item["name"], item["html_url"], item.get("description") or "", int(item.get("stargazers_count", 0)), latest))
    flagship_name = flagship.split("/")[1]
    for legacy in history:
        releases.extend(repo_releases(legacy, flagship_name))
    repos.sort(key=lambda repo: (-repo.stars, repo.name.lower()))
    unique = {(release.repo, release.tag): release for release in reversed(releases)}
    ordered = sorted(unique.values(), key=lambda release: (release.published, release.repo, release.tag), reverse=True)
    return Snapshot(tuple(repos), tuple(ordered), first_commit(flagship), commit_activity(flagship))
