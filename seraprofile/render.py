from __future__ import annotations

import hashlib
from datetime import date
from html import escape
from pathlib import Path
from typing import Any

from .banners import Palette, render_banner
from .registry import MONTHS_EN, Match, Repo, Snapshot

TEMPLATE_PATH = Path(__file__).with_name("template.md")


def short_date(day: date) -> str:
    return f"{MONTHS_EN[day.month - 1][:3]} {day.day}, {day.year}"


def banner_files(match: Match, snapshot: Snapshot, day: date) -> dict[str, str]:
    event = match.event
    art = str(event["art"])
    banner = event["banner"]
    commits = tuple(snapshot.monthly_commits(match.window.end.year))
    files: dict[str, str] = {}
    for mode in ("light", "dark"):
        palette = Palette.from_dict(event["palette"][mode], mode == "dark")
        files[f"{match.id}-{mode}.svg"] = render_banner(
            art,
            palette,
            match.text(banner["eyebrow"]),
            match.text(banner["title"]),
            match.text(banner["subtitle"]),
            match.values,
            commits,
            match.window.end.year,
        )
    return files


def fingerprint(content: str) -> str:
    return hashlib.sha1(content.encode("utf-8")).hexdigest()[:10]


def banner_block(match: Match, files: dict[str, str]) -> str:
    light, dark = f"{match.id}-light.svg", f"{match.id}-dark.svg"
    alt = escape(f"{match.text(match.event['banner']['title'])}. {match.text(match.event['banner']['subtitle'])}", quote=False).replace('"', "&quot;")
    return (
        '<p align="center">\n'
        "  <picture>\n"
        f'    <source media="(prefers-color-scheme: dark)" srcset="banners/{dark}?v={fingerprint(files[dark])}">\n'
        f'    <img src="banners/{light}?v={fingerprint(files[light])}" alt="{alt}" width="100%">\n'
        "  </picture>\n"
        "</p>\n"
    )


def note_block(match: Match) -> str:
    copy = match.event.get("copy", {})
    english = match.text(str(copy.get("en", ""))).strip()
    french = match.text(str(copy.get("fr", ""))).strip()
    lead = match.values.get("countdown", "").strip()
    lines = [f"<b>{escape(lead, quote=False)}</b>"] if lead else []
    if english:
        lines.append(escape(english, quote=False))
    if french:
        lines.append(f'<sub><i lang="fr">{escape(french, quote=False)}</i></sub>')
    if not lines:
        return ""
    return '\n<p align="center">' + "<br>\n".join(lines) + "</p>\n"


def releases_block(snapshot: Snapshot, day: date, window: int) -> str:
    seen: set[str] = set()
    items: list[str] = []
    for release in snapshot.recent_releases(day, window):
        if release.repo in seen:
            continue
        seen.add(release.repo)
        items.append(f'<a href="{escape(release.url)}">{escape(release.name, quote=False)}</a> <sub>{short_date(release.published)}</sub>')
    if not items:
        return ""
    return '\n<p align="center"><b>Fresh releases</b> · ' + " · ".join(items) + "</p>\n"


def about(repo: Repo, overrides: dict[str, str]) -> str:
    text = overrides.get(repo.name) or repo.description.split(" — ")[-1].strip()
    return (text[:1].upper() + text[1:]).replace("|", "/")


def stats_block(snapshot: Snapshot, overrides: dict[str, str]) -> str:
    if not snapshot.repos:
        return ""
    rows = []
    for repo in snapshot.repos:
        latest = repo.latest
        release = f"[{latest.tag}]({latest.url})" if latest else "unreleased"
        published = short_date(latest.published) if latest else ""
        rows.append(f"| **[{repo.name}]({repo.url})** | {about(repo, overrides)} | {repo.stars} | {release} | {published} |")
    total = sum(repo.stars for repo in snapshot.repos)
    return (
        "\n## At a glance\n\n"
        "| Repository | About | Stars | Latest release | Published |\n"
        "|---|---|--:|---|---|\n"
        + "\n".join(rows)
        + f"\n\n<sub>{total} stars across {len(snapshot.repos)} public repositories. Numbers refresh every day.</sub>\n"
    )


def edition_label(match: Match) -> str:
    if match.id == "default":
        return "Refreshed daily"
    eyebrow = match.text(match.event["banner"]["eyebrow"]).split("·")[-1].strip()
    return f"{eyebrow} · refreshed daily"


def render_readme(match: Match, snapshot: Snapshot, day: date, registry: dict[str, Any], files: dict[str, str]) -> str:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    window = next((int(event["rule"].get("window", 7)) for event in registry["events"] if event["rule"]["type"] == "release"), 7)
    blocks = {
        "banner": banner_block(match, files),
        "note": note_block(match),
        "releases": releases_block(snapshot, day, window),
        "stats": stats_block(snapshot, dict(registry.get("descriptions", {}))),
        "edition": escape(edition_label(match), quote=False),
    }
    for key, value in blocks.items():
        template = template.replace("{{" + key + "}}", value)
    return template
