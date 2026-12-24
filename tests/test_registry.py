from __future__ import annotations

import unittest
from datetime import date

from seraprofile.arts import ARTS
from seraprofile.registry import Match, load_registry
from seraprofile.rules import RULES, parse_rule
from seraprofile.snapshot import Release, Snapshot
from seraprofile.theme import MODES
from seraprofile.wording import ordinal
from tests.fixtures import RELEASE, SNAPSHOT

REQUIRED_EVENTS = (
    "new-year",
    "lunar-new-year",
    "valentines",
    "april-fools",
    "easter",
    "halloween",
    "christmas",
    "end-of-year",
    "seraplot-anniversary",
    "fresh-release",
)

SEASONS = {
    date(2026, 12, 22): "christmas",
    date(2026, 12, 26): "christmas",
    date(2026, 12, 28): "end-of-year",
    date(2027, 1, 2): "new-year",
    date(2027, 1, 18): "seraplot-anniversary",
    date(2027, 2, 6): "lunar-new-year",
    date(2027, 2, 14): "valentines",
    date(2027, 3, 26): "easter",
    date(2027, 4, 1): "april-fools",
    date(2027, 10, 31): "halloween",
    date(2027, 6, 10): "default",
}

CHRISTMAS_COUNTDOWN = {
    date(2026, 12, 22): "3 days until Christmas",
    date(2026, 12, 24): "Christmas Eve",
    date(2026, 12, 25): "Merry Christmas",
    date(2026, 12, 26): "Happy Boxing Day",
}

ORDINALS = {
    1: "1st",
    2: "2nd",
    3: "3rd",
    4: "4th",
    11: "11th",
    12: "12th",
    13: "13th",
    21: "21st",
    22: "22nd",
    101: "101st",
}

DESKTOP_RELEASE = Release(
    repo="sera-desktop",
    tag="v0.2.0",
    name="Sera Desktop 0.2.0",
    published=date(2027, 6, 8),
    url="https://example.invalid/d",
)


class RegistryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = load_registry()

    def select(self, day: date, snapshot: Snapshot = SNAPSHOT) -> Match:
        return self.registry.select(day, snapshot)

    def pick(self, day: date, snapshot: Snapshot = SNAPSHOT) -> str:
        return self.select(day, snapshot).id

    def active(self, day: date) -> list[str]:
        return [match.id for match in self.registry.matches(day, SNAPSHOT)]

    def test_registry_is_well_formed(self) -> None:
        ids = [event.id for event in self.registry.events]
        self.assertEqual(len(ids), len(set(ids)))

        for event in (self.registry.default, *self.registry.events):
            with self.subTest(event=event.id):
                for mode in MODES:
                    self.assertGreaterEqual(len(event.palettes[mode].accents), 4)

                for key in ("eyebrow", "title", "subtitle"):
                    self.assertTrue(getattr(event.banner, key))

                self.assertIn(event.art, ARTS)

    def test_required_events_exist(self) -> None:
        ids = {event.id for event in self.registry.events}

        for required in REQUIRED_EVENTS:
            self.assertIn(required, ids)

    def test_every_rule_type_is_registered(self) -> None:
        self.assertEqual(
            set(RULES),
            {"always", "fixed", "easter", "table", "anniversary", "release"},
        )

        with self.assertRaises(ValueError):
            parse_rule({"rule": {"type": "lunar-eclipse"}})

    def test_seasonal_calendar(self) -> None:
        for day, event in SEASONS.items():
            with self.subTest(day=day):
                self.assertEqual(self.pick(day), event)

    def test_priority_resolves_overlaps(self) -> None:
        self.assertEqual(self.active(date(2026, 12, 31))[:2], ["new-year", "end-of-year"])
        self.assertEqual(self.pick(date(2026, 12, 31)), "new-year")

    def test_seasonal_events_outrank_fresh_releases(self) -> None:
        self.assertEqual(self.active(date(2026, 12, 22)), ["christmas", "fresh-release"])

    def test_fresh_release_shows_outside_seasons(self) -> None:
        snapshot = Snapshot(
            repos=SNAPSHOT.repos,
            releases=(DESKTOP_RELEASE, RELEASE),
            first_commit=SNAPSHOT.first_commit,
        )

        match = self.select(date(2027, 6, 10), snapshot)

        self.assertEqual(match.id, "fresh-release")
        self.assertEqual(match.banner.title, "Sera Desktop 0.2.0")
        self.assertEqual(self.pick(date(2027, 6, 15), snapshot), "default")

    def test_release_window_is_seven_days(self) -> None:
        self.assertEqual(self.registry.release_window, 7)
        self.assertEqual(len(SNAPSHOT.recent_releases(date(2026, 12, 25), 7)), 1)
        self.assertEqual(SNAPSHOT.recent_releases(date(2026, 12, 26), 7), [])
        self.assertEqual(SNAPSHOT.recent_releases(date(2026, 12, 18), 7), [])

    def test_christmas_countdown(self) -> None:
        for day, text in CHRISTMAS_COUNTDOWN.items():
            with self.subTest(day=day):
                self.assertEqual(self.select(day).values["countdown"], text)

    def test_new_year_text_uses_the_new_year(self) -> None:
        match = self.select(date(2026, 12, 31))

        self.assertEqual(match.banner.title, "Hello, 2027")
        self.assertEqual(match.values["countdown"], "New Year's Eve: 2027 starts tonight")

    def test_lunar_new_year_label(self) -> None:
        match = self.select(date(2028, 1, 27))

        self.assertEqual(match.id, "lunar-new-year")
        self.assertEqual(match.banner.title, "Year of the Monkey")
        self.assertEqual(match.values["label_fr"], "Singe")

    def test_anniversary_values(self) -> None:
        match = self.select(date(2028, 1, 17))

        self.assertEqual(match.id, "seraplot-anniversary")
        self.assertEqual(match.banner.title, "2 years of SeraPlot")
        self.assertEqual(match.values["ordinal"], "2nd")

    def test_anniversary_falls_back_without_api_data(self) -> None:
        self.assertEqual(self.pick(date(2027, 1, 17), Snapshot()), "seraplot-anniversary")

    def test_ordinals(self) -> None:
        for value, expected in ORDINALS.items():
            with self.subTest(value=value):
                self.assertEqual(ordinal(value), expected)

    def test_snapshot_round_trip(self) -> None:
        self.assertEqual(Snapshot.from_dict(SNAPSHOT.to_dict()), SNAPSHOT)


if __name__ == "__main__":
    unittest.main()
