"""Tests for Saudi VAT registration number validation."""

from __future__ import annotations

import pytest

from saudi_validators.exceptions import VATValidationError
from saudi_validators.vat import is_valid_vat, validate_vat


@pytest.mark.parametrize(
    ("raw_vat", "expected"),
    [
        ("300000000000003", "300000000000003"),
        ("312345678901293", "312345678901293"),  # ends with 93, not 03: valid per ZATCA
        ("399999999999993", "399999999999993"),
        ("300 1234 5678 9003", "300123456789003"),
        ("300-1234-5678-9013", "300123456789013"),
        ("٣٠٠١٢٣٤٥٦٧٨٩٠١٣", "300123456789013"),  # Arabic-Indic digits
        ("۳۰۰۱۲۳۴۵۶۷۸۹۰۱۳", "300123456789013"),  # Persian digits
    ],
)
def test_valid_vat_numbers(raw_vat: str, expected: str) -> None:
    assert is_valid_vat(raw_vat) is True
    assert validate_vat(raw_vat) == expected


@pytest.mark.parametrize(
    ("bad_vat", "expected_fragment"),
    [
        ("", "must not be empty"),
        ("   ---  ", "must not be empty"),
        ("30012345678900A", "only digits"),
        ("30012345678903", "exactly 15 digits"),
        ("3001234567890003", "exactly 15 digits"),
        ("200123456789003", "must start with '3'"),
        ("300123456789001", "must end with '3'"),
    ],
)
def test_invalid_vat_numbers(bad_vat: str, expected_fragment: str) -> None:
    assert is_valid_vat(bad_vat) is False
    with pytest.raises(VATValidationError, match=expected_fragment):
        validate_vat(bad_vat)


def test_vat_non_string_rejected() -> None:
    assert is_valid_vat(300000000000003) is False  # type: ignore[arg-type]
    with pytest.raises(VATValidationError, match="must be a string"):
        validate_vat(300000000000003)  # type: ignore[arg-type]
