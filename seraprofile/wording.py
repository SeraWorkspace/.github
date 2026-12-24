from __future__ import annotations

from datetime import date

MONTHS = {
    "en": (
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ),
    "fr": (
        "janvier",
        "février",
        "mars",
        "avril",
        "mai",
        "juin",
        "juillet",
        "août",
        "septembre",
        "octobre",
        "novembre",
        "décembre",
    ),
}

YEAR_WORDS = {
    "en": ("year", "years"),
    "fr": ("an", "ans"),
}

ORDINAL_SUFFIXES = {1: "st", 2: "nd", 3: "rd"}


def month_name(day: date, language: str = "en") -> str:
    return MONTHS[language][day.month - 1]


def date_en(day: date) -> str:
    return f"{month_name(day)} {day.day}, {day.year}"


def date_fr(day: date) -> str:
    number = "1er" if day.day == 1 else day.day
    return f"{number} {month_name(day, 'fr')} {day.year}"


def short_date(day: date) -> str:
    return f"{month_name(day)[:3]} {day.day}, {day.year}"


def ordinal(value: int) -> str:
    teen = 10 <= value % 100 <= 20
    suffix = "th" if teen else ORDINAL_SUFFIXES.get(value % 10, "th")
    return f"{value}{suffix}"


def year_word(count: int, language: str = "en") -> str:
    single, plural = YEAR_WORDS[language]
    return single if count == 1 else plural
