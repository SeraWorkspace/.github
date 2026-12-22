from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone


@dataclass(frozen=True)
class Window:
    start: date
    end: date

    def contains(self, day: date) -> bool:
        return self.start <= day <= self.end

    @property
    def length(self) -> int:
        return (self.end - self.start).days + 1


def easter_sunday(year: int) -> date:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def last_sunday(year: int, month: int) -> date:
    probe = date(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)
    return probe - timedelta(days=(probe.weekday() + 1) % 7)


def paris_offset(moment: datetime) -> timedelta:
    utc = moment.astimezone(timezone.utc)
    year = utc.year
    summer_start = datetime.combine(last_sunday(year, 3), datetime.min.time(), timezone.utc) + timedelta(hours=1)
    summer_end = datetime.combine(last_sunday(year, 10), datetime.min.time(), timezone.utc) + timedelta(hours=1)
    return timedelta(hours=2) if summer_start <= utc < summer_end else timedelta(hours=1)


def paris_today(now: datetime | None = None) -> date:
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    utc = moment.astimezone(timezone.utc)
    return (utc + paris_offset(utc)).date()


def month_day(text: str, year: int) -> date:
    month, day = (int(part) for part in text.split("-"))
    if month == 2 and day == 29:
        try:
            return date(year, 2, 29)
        except ValueError:
            return date(year, 2, 28)
    return date(year, month, day)


def fixed_window(start: str, end: str, day: date) -> Window | None:
    for year in (day.year - 1, day.year):
        first = month_day(start, year)
        last = month_day(end, year)
        if last < first:
            last = month_day(end, year + 1)
        window = Window(first, last)
        if window.contains(day):
            return window
    return None


def offset_window(anchor: date, offset: int, length: int) -> Window:
    start = anchor + timedelta(days=offset)
    return Window(start, start + timedelta(days=max(length, 1) - 1))


def easter_window(offset: int, length: int, day: date) -> Window | None:
    for year in (day.year - 1, day.year, day.year + 1):
        window = offset_window(easter_sunday(year), offset, length)
        if window.contains(day):
            return window
    return None


def anniversary_window(origin: date, length: int, day: date) -> tuple[Window, int] | None:
    for year in (day.year - 1, day.year):
        years = year - origin.year
        if years < 1:
            continue
        window = offset_window(month_day(origin.strftime("%m-%d"), year), 0, length)
        if window.contains(day):
            return window, years
    return None


def days_until(window: Window, target: str, day: date) -> int:
    goal = month_day(target, window.start.year)
    if goal < window.start:
        goal = month_day(target, window.start.year + 1)
    return (goal - day).days
