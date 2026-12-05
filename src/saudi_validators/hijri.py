"""Gregorian <-> Umm al-Qura Hijri date conversion utilities backed by hijridate."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

from hijridate import Gregorian, Hijri


@dataclass(frozen=True)
class HijriDate:
    """Represents a date in the Umm al-Qura Hijri calendar."""

    year: int
    month: int
    day: int

    def format(self) -> str:
        """Format the Hijri date as YYYY/MM/DD."""
        return f"{self.year:04d}/{self.month:02d}/{self.day:02d}"

    def __str__(self) -> str:
        return self.format()


def to_hijri(gregorian_date: date | datetime) -> HijriDate:
    """Convert a Gregorian date (or datetime) to an Umm al-Qura HijriDate.

    Args:
        gregorian_date: A ``datetime.date`` or ``datetime.datetime`` instance.

    Returns:
        Corresponding ``HijriDate`` according to the Umm al-Qura calendar.

    Raises:
        TypeError: If ``gregorian_date`` is not a date or datetime instance.
        ValueError: If the date is outside the supported Umm al-Qura range.
    """
    if isinstance(gregorian_date, datetime):
        target = gregorian_date.date()
    elif isinstance(gregorian_date, date):
        target = gregorian_date
    else:
        raise TypeError("gregorian_date must be a datetime.date or datetime.datetime instance.")

    converted = Gregorian(target.year, target.month, target.day).to_hijri()
    return HijriDate(year=converted.year, month=converted.month, day=converted.day)


def to_gregorian(year: int, month: int, day: int) -> date:
    """Convert an Umm al-Qura Hijri (year, month, day) to a Gregorian ``datetime.date``.

    Args:
        year: Hijri year.
        month: Hijri month (1-12).
        day: Hijri day (1-30).

    Returns:
        Corresponding Gregorian ``datetime.date``.

    Raises:
        ValueError: If the Hijri date is invalid or out of the supported Umm al-Qura range.
    """
    converted = Hijri(year, month, day).to_gregorian()
    return date(converted.year, converted.month, converted.day)


def format_hijri(hijri_date: HijriDate) -> str:
    """Format a ``HijriDate`` as ``YYYY/MM/DD``."""
    if not isinstance(hijri_date, HijriDate):
        raise TypeError("hijri_date must be a HijriDate instance.")
    return hijri_date.format()
