from __future__ import annotations

import unittest
from datetime import date, datetime, timezone

from seraprofile.dates import Window, anniversary_window, days_until, easter_sunday, easter_window, fixed_window, last_sunday, paris_today


class EasterTest(unittest.TestCase):
    def test_known_easter_sundays(self) -> None:
        known = {
            1961: date(1961, 4, 2),
            2000: date(2000, 4, 23),
            2008: date(2008, 3, 23),
            2011: date(2011, 4, 24),
            2024: date(2024, 3, 31),
            2025: date(2025, 4, 20),
            2026: date(2026, 4, 5),
            2027: date(2027, 3, 28),
            2038: date(2038, 4, 25),
            2285: date(2285, 3, 22),
        }
        for year, expected in known.items():
            with self.subTest(year=year):
                self.assertEqual(easter_sunday(year), expected)

    def test_easter_is_always_a_sunday_in_range(self) -> None:
        for year in range(1900, 2201):
            day = easter_sunday(year)
            self.assertEqual(day.weekday(), 6)
            self.assertTrue(date(year, 3, 22) <= day <= date(year, 4, 25))

    def test_easter_window_covers_good_friday_to_monday(self) -> None:
        window = easter_window(-2, 4, date(2027, 3, 29))
        self.assertEqual(window, Window(date(2027, 3, 26), date(2027, 3, 29)))
        self.assertIsNone(easter_window(-2, 4, date(2027, 3, 30)))


class FixedWindowTest(unittest.TestCase):
    def test_plain_range(self) -> None:
        window = fixed_window("12-01", "12-26", date(2026, 12, 22))
        self.assertEqual(window, Window(date(2026, 12, 1), date(2026, 12, 26)))
        self.assertIsNone(fixed_window("12-01", "12-26", date(2026, 12, 27)))

    def test_range_wrapping_the_new_year(self) -> None:
        expected = Window(date(2026, 12, 31), date(2027, 1, 3))
        self.assertEqual(fixed_window("12-31", "01-03", date(2026, 12, 31)), expected)
        self.assertEqual(fixed_window("12-31", "01-03", date(2027, 1, 2)), expected)
        self.assertIsNone(fixed_window("12-31", "01-03", date(2027, 1, 4)))

    def test_single_day(self) -> None:
        self.assertEqual(fixed_window("04-01", "04-01", date(2027, 4, 1)), Window(date(2027, 4, 1), date(2027, 4, 1)))
        self.assertIsNone(fixed_window("04-01", "04-01", date(2027, 4, 2)))

    def test_leap_day_falls_back_on_common_years(self) -> None:
        self.assertEqual(fixed_window("02-29", "02-29", date(2027, 2, 28)), Window(date(2027, 2, 28), date(2027, 2, 28)))
        self.assertEqual(fixed_window("02-29", "02-29", date(2028, 2, 29)), Window(date(2028, 2, 29), date(2028, 2, 29)))


class AnniversaryTest(unittest.TestCase):
    def test_counts_full_years_only(self) -> None:
        origin = date(2026, 1, 17)
        self.assertIsNone(anniversary_window(origin, 3, date(2026, 1, 17)))
        found = anniversary_window(origin, 3, date(2027, 1, 18))
        self.assertIsNotNone(found)
        assert found is not None
        self.assertEqual(found, (Window(date(2027, 1, 17), date(2027, 1, 19)), 1))
        self.assertEqual(anniversary_window(origin, 3, date(2031, 1, 17)), (Window(date(2031, 1, 17), date(2031, 1, 19)), 5))
        self.assertIsNone(anniversary_window(origin, 3, date(2027, 1, 20)))


class CountdownTest(unittest.TestCase):
    def test_days_until_target_inside_window(self) -> None:
        window = Window(date(2026, 12, 1), date(2026, 12, 26))
        self.assertEqual(days_until(window, "12-25", date(2026, 12, 22)), 3)
        self.assertEqual(days_until(window, "12-25", date(2026, 12, 25)), 0)
        self.assertEqual(days_until(window, "12-25", date(2026, 12, 26)), -1)

    def test_days_until_target_across_years(self) -> None:
        window = Window(date(2026, 12, 31), date(2027, 1, 3))
        self.assertEqual(days_until(window, "01-01", date(2026, 12, 31)), 1)
        self.assertEqual(days_until(window, "01-01", date(2027, 1, 2)), -1)


class ParisTimeTest(unittest.TestCase):
    def test_last_sunday(self) -> None:
        self.assertEqual(last_sunday(2026, 3), date(2026, 3, 29))
        self.assertEqual(last_sunday(2026, 10), date(2026, 10, 25))
        self.assertEqual(last_sunday(2027, 12), date(2027, 12, 26))

    def test_winter_offset_rolls_the_day(self) -> None:
        self.assertEqual(paris_today(datetime(2026, 12, 31, 22, 59, tzinfo=timezone.utc)), date(2026, 12, 31))
        self.assertEqual(paris_today(datetime(2026, 12, 31, 23, 0, tzinfo=timezone.utc)), date(2027, 1, 1))

    def test_summer_offset_rolls_the_day(self) -> None:
        self.assertEqual(paris_today(datetime(2027, 7, 13, 21, 59, tzinfo=timezone.utc)), date(2027, 7, 13))
        self.assertEqual(paris_today(datetime(2027, 7, 13, 22, 0, tzinfo=timezone.utc)), date(2027, 7, 14))

    def test_dst_boundaries(self) -> None:
        self.assertEqual(paris_today(datetime(2026, 3, 29, 0, 59, tzinfo=timezone.utc)), date(2026, 3, 29))
        self.assertEqual(paris_today(datetime(2026, 10, 24, 22, 30, tzinfo=timezone.utc)), date(2026, 10, 25))
        self.assertEqual(paris_today(datetime(2026, 10, 25, 22, 30, tzinfo=timezone.utc)), date(2026, 10, 25))


if __name__ == "__main__":
    unittest.main()
