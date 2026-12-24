from __future__ import annotations

import unittest
import xml.etree.ElementTree as ElementTree
from datetime import date

from seraprofile.registry import Match, load_registry, match_event
from seraprofile.render import banner_files, render_readme
from tests.fixtures import SNAPSHOT

DAYS = (
    date(2026, 12, 22),
    date(2026, 12, 28),
    date(2027, 1, 1),
    date(2027, 1, 17),
    date(2027, 2, 7),
    date(2027, 2, 14),
    date(2027, 3, 28),
    date(2027, 4, 1),
    date(2027, 10, 30),
    date(2027, 6, 10),
)

BANNER_LIMIT = 100_000


def outside_style(svg: str) -> str:
    before, rest = svg.split("<style>", 1)
    return before + rest.split("</style>", 1)[1]


class RenderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = load_registry()

    def select(self, day: date) -> Match:
        return self.registry.select(day, SNAPSHOT)

    def readme(self, day: date) -> str:
        match = self.select(day)

        return render_readme(
            match=match,
            snapshot=SNAPSHOT,
            day=day,
            registry=self.registry,
            files=banner_files(match=match, snapshot=SNAPSHOT),
        )

    def test_every_banner_is_small_valid_and_motion_safe(self) -> None:
        for day in DAYS:
            files = banner_files(match=self.select(day), snapshot=SNAPSHOT)

            for name, svg in files.items():
                with self.subTest(banner=name):
                    root = ElementTree.fromstring(svg)

                    self.assertLess(len(svg.encode("utf-8")), BANNER_LIMIT)
                    self.assertTrue(root.tag.endswith("svg"))
                    self.assertIn("prefers-reduced-motion:reduce", svg)
                    self.assertNotIn("<script", svg)
                    self.assertNotIn("{", outside_style(svg))

    def test_release_banner_renders(self) -> None:
        event = self.registry.event("fresh-release")
        match = match_event(event, date(2026, 12, 22), SNAPSHOT)
        assert match is not None

        files = banner_files(match=match, snapshot=SNAPSHOT)
        self.assertIn("v2.8.9.post5", files["fresh-release-light.svg"])

    def test_readme_wires_both_color_schemes(self) -> None:
        readme = self.readme(date(2026, 12, 22))
        dark = 'media="(prefers-color-scheme: dark)" srcset="banners/christmas-dark.svg?v='

        self.assertIn(dark, readme)
        self.assertIn('src="banners/christmas-light.svg?v=', readme)
        self.assertIn("3 days until Christmas", readme)
        self.assertIn("Fresh releases", readme)
        self.assertIn("## At a glance", readme)
        self.assertNotIn("{{", readme)

    def test_default_readme_has_no_event_note(self) -> None:
        readme = self.readme(date(2027, 6, 10))

        self.assertIn("banners/default-light.svg", readme)
        self.assertNotIn("<b>Fresh releases</b>", readme)


if __name__ == "__main__":
    unittest.main()
