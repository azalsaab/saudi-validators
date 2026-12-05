"""Tests for Umm al-Qura Hijri date conversions and digit formatting."""

from __future__ import annotations

from datetime import date, datetime

import pytest

from saudi_validators.hijri import HijriDate, format_hijri, to_gregorian, to_hijri


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Requested correspondence 2026-11-19 -> 1448/05/08 does not match "
        "hijridate 2.6.0 (Umm al-Qura): 2026-11-19 maps to 1448/06/09, "
        "while 1448/05/08 maps to 2026-10-19."
    ),
)
def test_requested_date_correspondence_2026_11_19() -> None:
    h = to_hijri(date(2026, 11, 19))
    assert format_hijri(h, digits="latin") == "1448/05/08"
    assert format_hijri(h, digits="arabic") == "١٤٤٨/٠٥/٠٨"


def test_umm_al_qura_conversions_verified_with_hijridate() -> None:
    # Verified directly against hijridate 2.6.0 Umm al-Qura table
    h_oct = to_hijri(date(2026, 10, 19))
    assert h_oct == HijriDate(1448, 5, 8)
    assert format_hijri(h_oct) == "1448/05/08"
    assert format_hijri(h_oct, digits="latin") == "1448/05/08"
    assert format_hijri(h_oct, digits="arabic") == "١٤٤٨/٠٥/٠٨"
    assert str(h_oct) == "1448/05/08"
    assert to_gregorian(1448, 5, 8) == date(2026, 10, 19)

    h_nov = to_hijri(date(2026, 11, 19))
    assert h_nov == HijriDate(1448, 6, 9)
    assert format_hijri(h_nov, digits="latin") == "1448/06/09"
    assert format_hijri(h_nov, digits="arabic") == "١٤٤٨/٠٦/٠٩"
    assert to_gregorian(1448, 6, 9) == date(2026, 11, 19)


def test_hijri_arabic_digits_use_only_u0660_to_u0669() -> None:
    formatted = format_hijri(HijriDate(1448, 5, 8), digits="arabic")
    assert formatted == "١٤٤٨/٠٥/٠٨"
    for ch in formatted:
        if ch != "/":
            assert "\u0660" <= ch <= "\u0669"


def test_to_hijri_accepts_datetime_and_roundtrips() -> None:
    dt = datetime(2026, 12, 5, 8, 30, 0)
    hijri_dt = to_hijri(dt)
    assert to_gregorian(hijri_dt.year, hijri_dt.month, hijri_dt.day) == dt.date()


def test_hijri_invalid_inputs() -> None:
    with pytest.raises(TypeError):
        to_hijri("2026-12-05")  # type: ignore[arg-type]

    with pytest.raises(TypeError):
        format_hijri(date(2026, 12, 5))  # type: ignore[arg-type]

    with pytest.raises(TypeError, match="must be integers"):
        to_gregorian(1448, True, 1)  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="Unsupported digits"):
        format_hijri(HijriDate(1448, 5, 8), digits="persian")

    with pytest.raises(ValueError, match="Unsupported digits"):
        HijriDate(1448, 5, 8).format(digits="english")

    with pytest.raises(ValueError, match="month"):
        to_gregorian(1448, 13, 1)

    with pytest.raises(ValueError, match="day"):
        to_gregorian(1448, 5, 31)
