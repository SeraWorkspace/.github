from __future__ import annotations

import os
import unittest
from datetime import date
from pathlib import Path

from seraprofile.registry import load_registry
from seraprofile.render import banner_files, render_readme
from tests.fixtures import SNAPSHOT

GOLDEN = Path(__file__).with_name("golden")

TEMPLATE = GOLDEN / "template.md"

DAYS = (
    date(2026, 12, 22),
    date(2027, 1, 18),
    date(2027, 6, 10),
)

UPDATE = os.environ.get("SERAPROFILE_GOLDEN") == "update"


def render_day(day: date) -> dict[str, str]:
    registry = load_registry()
    match = registry.select(day, SNAPSHOT)
    files = banner_files(match=match, snapshot=SNAPSHOT)

    readme = render_readme(
        match=match,
        snapshot=SNAPSHOT,
        day=day,
        registry=registry,
        files=files,
        template=TEMPLATE,
    )

    return {**files, "README.md": readme}


def store(fixture: Path, content: str) -> None:
    fixture.parent.mkdir(parents=True, exist_ok=True)
    fixture.write_text(content, encoding="utf-8", newline="\n")


class GoldenTest(unittest.TestCase):
    def test_rendering_matches_the_fixtures(self) -> None:
        for day in DAYS:
            for name, content in render_day(day).items():
                fixture = GOLDEN / day.isoformat() / name

                if UPDATE:
                    store(fixture, content)

                with self.subTest(day=day, file=name):
                    self.assertEqual(content, fixture.read_text(encoding="utf-8"))

    def test_every_fixture_is_still_rendered(self) -> None:
        for day in DAYS:
            rendered = set(render_day(day))
            stored = {path.name for path in (GOLDEN / day.isoformat()).iterdir()}

            with self.subTest(day=day):
                self.assertEqual(stored, rendered)


if __name__ == "__main__":
    unittest.main()
