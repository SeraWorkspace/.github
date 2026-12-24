from __future__ import annotations

from calendar import isleap
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from functools import cache

from .common import first

ONE_DAY = timedelta(days=1)

PARIS = {
    "winter": timedelta(hours=1),
    "summer": timedelta(hours=2),
    "switch": timedelta(hours=1),
}

SUMMER_MONTHS = (3, 10)


@dataclass(frozen=True, slots=True)
class Window:
    start: date
    end: date

    @classmethod
    def starting(cls, start: date, *, days: int) -> Window:
        return cls(start, start + timedelta(days=days - 1))

    def contains(self, day: date) -> bool:
        return self.start <= day <= self.end

    @property
    def length(self) -> int:
        return (self.end - self.start).days + 1


def covering(windows: Iterable[Window], day: date) -> Window | None:
    return first(windows, lambda window: window.contains(day))


@cache
def easter_sunday(year: int) -> date:
    golden = year % 19
    century, rest = divmod(year, 100)
    leap_century, century_rest = divmod(century, 4)
    correction = (century + 8) // 25
    moon = (century - correction + 1) // 3

    epact = (19 * golden + century - leap_century - moon + 15) % 30
    leap_year, year_rest = divmod(rest, 4)
    weekday = (32 + 2 * century_rest + 2 * leap_year - epact - year_rest) % 7
    shift = (golden + 11 * epact + 22 * weekday) // 451

    month, day = divmod(epact + weekday - 7 * shift + 114, 31)
    return date(year, month, day + 1)


@cache
def last_sunday(year: int, month: int) -> date:
    month_end = date(year + month // 12, month % 12 + 1, 1) - ONE_DAY
    return month_end - timedelta(days=(month_end.weekday() + 1) % 7)


def clock_change(year: int, month: int) -> datetime:
    midnight = datetime.combine(last_sunday(year, month), time.min, UTC)
    return midnight + PARIS["switch"]


def paris_offset(moment: datetime) -> timedelta:
    utc = moment.astimezone(UTC)
    spring, autumn = (clock_change(utc.year, month) for month in SUMMER_MONTHS)

    if spring <= utc < autumn:
        return PARIS["summer"]

    return PARIS["winter"]


def paris_today(now: datetime | None = None) -> date:
    moment = now or datetime.now(UTC)

    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)

    utc = moment.astimezone(UTC)
    return (utc + paris_offset(utc)).date()


@cache
def month_day(text: str, year: int) -> date:
    month, day = (int(part) for part in text.split("-"))

    if (month, day) == (2, 29) and not isleap(year):
        return date(year, 2, 28)

    return date(year, month, day)


def season(start: str, end: str, year: int) -> Window:
    first_day = month_day(start, year)
    last_day = month_day(end, year)

    if last_day < first_day:
        last_day = month_day(end, year + 1)

    return Window(first_day, last_day)


def fixed_window(start: str, end: str, day: date) -> Window | None:
    seasons = (season(start, end, year) for year in (day.year - 1, day.year))
    return covering(seasons, day)


def offset_window(anchor: date, offset: int, length: int) -> Window:
    return Window.starting(anchor + timedelta(days=offset), days=max(length, 1))


def easter_window(offset: int, length: int, day: date) -> Window | None:
    years = (day.year - 1, day.year, day.year + 1)
    windows = (offset_window(easter_sunday(year), offset, length) for year in years)
    return covering(windows, day)


def anniversaries(origin: date, length: int, day: date) -> Iterator[tuple[Window, int]]:
    for year in (day.year - 1, day.year):
        years = year - origin.year

        if years < 1:
            continue

        anchor = month_day(origin.strftime("%m-%d"), year)
        yield offset_window(anchor, 0, length), years


def anniversary_window(origin: date, length: int, day: date) -> tuple[Window, int] | None:
    found = anniversaries(origin, length, day)
    return first(found, lambda candidate: candidate[0].contains(day))


def days_until(window: Window, target: str, day: date) -> int:
    goal = month_day(target, window.start.year)

    if goal < window.start:
        goal = month_day(target, window.start.year + 1)

    return (goal - day).days
