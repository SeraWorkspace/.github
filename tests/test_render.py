from __future__ import annotations

import unittest
import xml.etree.ElementTree as ElementTree
from datetime import date

from seraprofile.registry import load_registry, match_event, select_event
from seraprofile.render import banner_files, render_readme
from tests.test_registry import SNAPSHOT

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


class RenderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = load_registry()

    def test_every_banner_is_small_valid_and_motion_safe(self) -> None:
        for day in DAYS:
            match = select_event(self.registry, day, SNAPSHOT)
            for name, svg in banner_files(match, SNAPSHOT, day).items():
                with self.subTest(banner=name):
                    self.assertLess(len(svg.encode("utf-8")), 100_000)
                    root = ElementTree.fromstring(svg)
                    self.assertTrue(root.tag.endswith("svg"))
                    self.assertIn("prefers-reduced-motion:reduce", svg)
                    self.assertNotIn("<script", svg)
                    self.assertNotIn("{", svg.split("<style>")[0] + svg.split("</style>")[1])

    def test_release_banner_renders(self) -> None:
        event = next(event for event in self.registry["events"] if event["id"] == "fresh-release")
        match = match_event(event, date(2026, 12, 22), SNAPSHOT)
        assert match is not None
        files = banner_files(match, SNAPSHOT, date(2026, 12, 22))
        self.assertIn("v2.8.9.post5", files["fresh-release-light.svg"])

    def test_readme_wires_both_color_schemes(self) -> None:
        day = date(2026, 12, 22)
        match = select_event(self.registry, day, SNAPSHOT)
        files = banner_files(match, SNAPSHOT, day)
        readme = render_readme(match, SNAPSHOT, day, self.registry, files)
        self.assertIn('media="(prefers-color-scheme: dark)" srcset="banners/christmas-dark.svg?v=', readme)
        self.assertIn('src="banners/christmas-light.svg?v=', readme)
        self.assertIn("3 days until Christmas", readme)
        self.assertIn("Fresh releases", readme)
        self.assertIn("## At a glance", readme)
        self.assertNotIn("{{", readme)

    def test_default_readme_has_no_event_note(self) -> None:
        day = date(2027, 6, 10)
        match = select_event(self.registry, day, SNAPSHOT)
        readme = render_readme(match, SNAPSHOT, day, self.registry, banner_files(match, SNAPSHOT, day))
        self.assertIn("banners/default-light.svg", readme)
        self.assertNotIn("<b>Fresh releases</b>", readme)


if __name__ == "__main__":
    unittest.main()
