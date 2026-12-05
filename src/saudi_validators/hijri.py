"""Gregorian <-> Umm al-Qura Hijri date conversion utilities backed by hijridate."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

from hijridate import Gregorian, Hijri

_LATIN_TO_ARABIC_INDIC = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
_SUPPORTED_DIGIT_SYSTEMS = ("latin", "arabic")


@dataclass(frozen=True)
class HijriDate:
    """Represents a date in the Umm al-Qura Hijri calendar."""

    year: int
    month: int
    day: int

    def format(self, digits: str = "latin") -> str:
        """Format the Hijri date as YYYY/MM/DD in Latin or Arabic-Indic digits.

        Args:
            digits: ``"latin"`` (default, e.g. ``1448/05/08``) or ``"arabic"``
                (Arabic-Indic U+0660-U+0669, e.g. ``١٤٤٨/٠٥/٠٨``).

        Raises:
            ValueError: If ``digits`` is not ``"latin"`` or ``"arabic"``.
        """
        if digits not in _SUPPORTED_DIGIT_SYSTEMS:
            supported = ", ".join(repr(d) for d in _SUPPORTED_DIGIT_SYSTEMS)
            raise ValueError(f"Unsupported digits value {digits!r}. Expected one of: {supported}.")

        formatted = f"{self.year:04d}/{self.month:02d}/{self.day:02d}"
        if digits == "arabic":
            return formatted.translate(_LATIN_TO_ARABIC_INDIC)
        return formatted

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
        TypeError: If ``year``, ``month``, or ``day`` is not an integer (or is a bool).
        ValueError: If the Hijri date is invalid or out of the supported Umm al-Qura range.
    """
    if any(isinstance(v, bool) or not isinstance(v, int) for v in (year, month, day)):
        raise TypeError("year, month, and day must be integers.")

    converted = Hijri(year, month, day).to_gregorian()
    return date(converted.year, converted.month, converted.day)


def format_hijri(hijri_date: HijriDate, digits: str = "latin") -> str:
    """Format a ``HijriDate`` as ``YYYY/MM/DD`` in Latin or Arabic-Indic digits.

    Args:
        hijri_date: A ``HijriDate`` instance.
        digits: ``"latin"`` (default) or ``"arabic"`` (U+0660-U+0669).

    Returns:
        Formatted Hijri date string with zero-padded month and day.

    Raises:
        TypeError: If ``hijri_date`` is not a ``HijriDate`` instance.
        ValueError: If ``digits`` is not ``"latin"`` or ``"arabic"``.
    """
    if not isinstance(hijri_date, HijriDate):
        raise TypeError("hijri_date must be a HijriDate instance.")
    return hijri_date.format(digits=digits)
