from __future__ import annotations

import unittest
from datetime import date

from seraprofile.registry import Release, Repo, Snapshot, active_events, load_registry, ordinal, select_event

RELEASE = Release("Sera-workspace", "v2.8.9.post5", "SeraPlot v2.8.9.post5", date(2026, 12, 19), "https://example.invalid/r")
SNAPSHOT = Snapshot(
    (Repo("Sera-workspace", "https://example.invalid", "engine", 3, RELEASE),),
    (RELEASE,),
    date(2026, 1, 17),
    {"2026-08": 717, "2026-12": 239},
)


class RegistryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = load_registry()

    def pick(self, day: date, snapshot: Snapshot = SNAPSHOT) -> str:
        return select_event(self.registry, day, snapshot).id

    def test_registry_is_well_formed(self) -> None:
        ids = [event["id"] for event in self.registry["events"]]
        self.assertEqual(len(ids), len(set(ids)))
        for event in [self.registry["default"], *self.registry["events"]]:
            with self.subTest(event=event["id"]):
                for mode in ("light", "dark"):
                    self.assertGreaterEqual(len(event["palette"][mode]["accents"]), 4)
                for key in ("eyebrow", "title", "subtitle"):
                    self.assertTrue(event["banner"][key])

    def test_required_events_exist(self) -> None:
        ids = {event["id"] for event in self.registry["events"]}
        for required in ("new-year", "lunar-new-year", "valentines", "april-fools", "easter", "halloween", "christmas", "end-of-year", "seraplot-anniversary", "fresh-release"):
            self.assertIn(required, ids)

    def test_seasonal_calendar(self) -> None:
        expected = {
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
        for day, event in expected.items():
            with self.subTest(day=day):
                self.assertEqual(self.pick(day), event)

    def test_priority_resolves_overlaps(self) -> None:
        overlapping = [match.id for match in active_events(self.registry, date(2026, 12, 31), SNAPSHOT)]
        self.assertEqual(overlapping[:2], ["new-year", "end-of-year"])
        self.assertEqual(self.pick(date(2026, 12, 31)), "new-year")

    def test_seasonal_events_outrank_fresh_releases(self) -> None:
        found = [match.id for match in active_events(self.registry, date(2026, 12, 22), SNAPSHOT)]
        self.assertEqual(found, ["christmas", "fresh-release"])

    def test_fresh_release_shows_outside_seasons(self) -> None:
        release = Release("sera-desktop", "v0.2.0", "Sera Desktop 0.2.0", date(2027, 6, 8), "https://example.invalid/d")
        snapshot = Snapshot(SNAPSHOT.repos, (release, RELEASE), SNAPSHOT.first_commit)
        match = select_event(self.registry, date(2027, 6, 10), snapshot)
        self.assertEqual(match.id, "fresh-release")
        self.assertEqual(match.text(match.event["banner"]["title"]), "Sera Desktop 0.2.0")
        self.assertEqual(self.pick(date(2027, 6, 15), snapshot), "default")

    def test_release_window_is_seven_days(self) -> None:
        self.assertEqual(len(SNAPSHOT.recent_releases(date(2026, 12, 25), 7)), 1)
        self.assertEqual(SNAPSHOT.recent_releases(date(2026, 12, 26), 7), [])
        self.assertEqual(SNAPSHOT.recent_releases(date(2026, 12, 18), 7), [])

    def test_christmas_countdown(self) -> None:
        values = {
            date(2026, 12, 22): "3 days until Christmas",
            date(2026, 12, 24): "Christmas Eve",
            date(2026, 12, 25): "Merry Christmas",
            date(2026, 12, 26): "Happy Boxing Day",
        }
        for day, text in values.items():
            with self.subTest(day=day):
                self.assertEqual(select_event(self.registry, day, SNAPSHOT).values["countdown"], text)

    def test_new_year_text_uses_the_new_year(self) -> None:
        match = select_event(self.registry, date(2026, 12, 31), SNAPSHOT)
        self.assertEqual(match.text(match.event["banner"]["title"]), "Hello, 2027")
        self.assertEqual(match.values["countdown"], "New Year's Eve: 2027 starts tonight")

    def test_lunar_new_year_label(self) -> None:
        match = select_event(self.registry, date(2028, 1, 27), SNAPSHOT)
        self.assertEqual(match.id, "lunar-new-year")
        self.assertEqual(match.text(match.event["banner"]["title"]), "Year of the Monkey")
        self.assertEqual(match.values["label_fr"], "Singe")

    def test_anniversary_values(self) -> None:
        match = select_event(self.registry, date(2028, 1, 17), SNAPSHOT)
        self.assertEqual(match.id, "seraplot-anniversary")
        self.assertEqual(match.text(match.event["banner"]["title"]), "2 years of SeraPlot")
        self.assertEqual(match.values["ordinal"], "2nd")

    def test_anniversary_falls_back_without_api_data(self) -> None:
        self.assertEqual(self.pick(date(2027, 1, 17), Snapshot()), "seraplot-anniversary")

    def test_ordinals(self) -> None:
        self.assertEqual([ordinal(value) for value in (1, 2, 3, 4, 11, 12, 13, 21, 22, 101)], ["1st", "2nd", "3rd", "4th", "11th", "12th", "13th", "21st", "22nd", "101st"])

    def test_snapshot_round_trip(self) -> None:
        self.assertEqual(Snapshot.from_dict(SNAPSHOT.to_dict()), SNAPSHOT)


if __name__ == "__main__":
    unittest.main()
