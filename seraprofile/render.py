from __future__ import annotations

import hashlib
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from html import escape
from pathlib import Path

from .banners import render_banner
from .common import Inventory, unique_by
from .registry import Match, Registry
from .snapshot import Release, Repo, Snapshot
from .theme import MODES
from .wording import short_date

TEMPLATE_PATH = Path(__file__).with_name("template.md")

CENTER = '<p align="center">'

TABLE_HEAD = (
    "| Repository | About | Stars | Latest release | Published |",
    "|---|---|--:|---|---|",
)


@dataclass(frozen=True, slots=True)
class Page:
    match: Match
    snapshot: Snapshot
    day: date
    registry: Registry
    files: Mapping[str, str]


Block = Callable[[Page], str]

BLOCKS: Inventory[Block] = Inventory()

block = BLOCKS.register


def plain(text: str) -> str:
    return escape(text, quote=False)


def banner_name(match: Match, mode: str) -> str:
    return f"{match.id}-{mode}.svg"


def fingerprint(content: str) -> str:
    return hashlib.sha1(content.encode("utf-8")).hexdigest()[:10]


def banner_files(*, match: Match, snapshot: Snapshot) -> dict[str, str]:
    headline = match.banner
    commits = tuple(snapshot.monthly_commits(match.window.end.year))

    return {
        banner_name(match, mode): render_banner(
            art=match.event.art,
            palette=match.event.palettes[mode],
            eyebrow=headline.eyebrow,
            title=headline.title,
            subtitle=headline.subtitle,
            values=match.values,
            commits=commits,
            seed=match.window.end.year,
        )
        for mode in MODES
    }


def asset(name: str, files: Mapping[str, str]) -> str:
    return f"banners/{name}?v={fingerprint(files[name])}"


@block("banner")
def banner_block(page: Page) -> str:
    light, dark = (banner_name(page.match, mode) for mode in MODES)
    headline = page.match.banner
    alt = plain(f"{headline.title}. {headline.subtitle}").replace('"', "&quot;")
    dark_source = asset(dark, page.files)
    light_source = asset(light, page.files)

    lines = (
        CENTER,
        "  <picture>",
        f'    <source media="(prefers-color-scheme: dark)" srcset="{dark_source}">',
        f'    <img src="{light_source}" alt="{alt}" width="100%">',
        "  </picture>",
        "</p>",
    )

    return "\n".join(lines) + "\n"


@block("note")
def note_block(page: Page) -> str:
    match = page.match
    english = match.text(match.event.copy.en).strip()
    french = match.text(match.event.copy.fr).strip()
    lead = match.values.get("countdown", "").strip()

    lines = []

    if lead:
        lines.append(f"<b>{plain(lead)}</b>")

    if english:
        lines.append(plain(english))

    if french:
        lines.append(f'<sub><i lang="fr">{plain(french)}</i></sub>')

    if not lines:
        return ""

    return f"\n{CENTER}" + "<br>\n".join(lines) + "</p>\n"


def release_link(release: Release) -> str:
    link = f'<a href="{escape(release.url)}">{plain(release.name)}</a>'
    return f"{link} <sub>{short_date(release.published)}</sub>"


@block("releases")
def releases_block(page: Page) -> str:
    recent = page.snapshot.recent_releases(page.day, page.registry.release_window)
    latest = unique_by(recent, key=lambda release: release.repo)
    items = [release_link(release) for release in latest]

    if not items:
        return ""

    return f"\n{CENTER}<b>Fresh releases</b> · " + " · ".join(items) + "</p>\n"


def about(repo: Repo, overrides: Mapping[str, str]) -> str:
    text = overrides.get(repo.name) or repo.description.split(" — ")[-1].strip()
    return (text[:1].upper() + text[1:]).replace("|", "/")


def repo_row(repo: Repo, overrides: Mapping[str, str]) -> str:
    latest = repo.latest
    release = f"[{latest.tag}]({latest.url})" if latest else "unreleased"
    published = short_date(latest.published) if latest else ""

    cells = (
        f"**[{repo.name}]({repo.url})**",
        about(repo, overrides),
        str(repo.stars),
        release,
        published,
    )

    return "| " + " | ".join(cells) + " |"


@block("stats")
def stats_block(page: Page) -> str:
    repos = page.snapshot.repos

    if not repos:
        return ""

    overrides = page.registry.descriptions
    rows = (repo_row(repo, overrides) for repo in repos)
    total = sum(repo.stars for repo in repos)

    footer = (
        f"<sub>{total} stars across {len(repos)} public repositories."
        " Numbers refresh every day.</sub>"
    )

    table = "\n".join((*TABLE_HEAD, *rows))
    return f"\n## At a glance\n\n{table}\n\n{footer}\n"


def edition_label(match: Match) -> str:
    if match.id == "default":
        return "Refreshed daily"

    eyebrow = match.banner.eyebrow.split("·")[-1].strip()
    return f"{eyebrow} · refreshed daily"


@block("edition")
def edition_block(page: Page) -> str:
    return plain(edition_label(page.match))


def render_readme(
    *,
    match: Match,
    snapshot: Snapshot,
    day: date,
    registry: Registry,
    files: Mapping[str, str],
    template: Path = TEMPLATE_PATH,
) -> str:
    page = Page(
        match=match,
        snapshot=snapshot,
        day=day,
        registry=registry,
        files=files,
    )

    readme = template.read_text(encoding="utf-8")

    for name, build in BLOCKS.items():
        readme = readme.replace("{{" + name + "}}", build(page))

    return readme
