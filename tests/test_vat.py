"""Tests for Saudi VAT registration number validation and VAT calculations."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from saudi_validators.data.vat import VAT_STANDARD_RATE
from saudi_validators.exceptions import CalculationError, VATValidationError
from saudi_validators.vat import add_vat, extract_vat, is_valid_vat, validate_vat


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


def test_vat_standard_rate_metadata() -> None:
    assert VAT_STANDARD_RATE.rate == Decimal("0.15")
    assert VAT_STANDARD_RATE.effective_date == date(2020, 7, 1)
    assert VAT_STANDARD_RATE.verified_at == "2026-12-05"
    assert any("zatca.gov.sa" in url for url in VAT_STANDARD_RATE.sources)


def test_add_vat_mandatory_and_custom_rates() -> None:
    res = add_vat(100)
    assert res.net_amount == Decimal("100.00")
    assert res.vat_amount == Decimal("15.00")
    assert res.gross_amount == Decimal("115.00")
    assert res.rate == Decimal("0.15")
    assert res.net_amount + res.vat_amount == res.gross_amount

    zero = add_vat(0)
    assert zero.vat_amount == Decimal("0.00")
    assert zero.gross_amount == Decimal("0.00")

    custom = add_vat(200, rate=Decimal("0.05"))
    assert custom.vat_amount == Decimal("10.00")
    assert custom.gross_amount == Decimal("210.00")
    assert custom.rate == Decimal("0.05")


def test_extract_vat_mandatory_cases() -> None:
    res_115 = extract_vat(115)
    assert res_115.net_amount == Decimal("100.00")
    assert res_115.vat_amount == Decimal("15.00")
    assert res_115.gross_amount == Decimal("115.00")
    assert res_115.net_amount + res_115.vat_amount == res_115.gross_amount

    res_100 = extract_vat(100)
    assert res_100.vat_amount == Decimal("13.04")
    assert res_100.net_amount == Decimal("86.96")
    assert res_100.gross_amount == Decimal("100.00")
    assert res_100.net_amount + res_100.vat_amount == res_100.gross_amount


@pytest.mark.parametrize(
    "gross",
    ["0", "0.01", "1", "9.99", "33.33", "99.95", "100", "250.50", "1234.56", "99999.99"],
)
def test_extract_and_add_vat_sum_invariant(gross: str) -> None:
    ext = extract_vat(gross)
    assert ext.net_amount + ext.vat_amount == ext.gross_amount

    added = add_vat(gross)
    assert added.net_amount + added.vat_amount == added.gross_amount


def test_vat_calculations_reject_negative_values() -> None:
    with pytest.raises(CalculationError, match="amount"):
        add_vat(-1)
    with pytest.raises(CalculationError, match="rate"):
        add_vat(100, rate=Decimal("-0.05"))
    with pytest.raises(CalculationError, match="gross_amount"):
        extract_vat(-0.01)
    with pytest.raises(CalculationError, match="rate"):
        extract_vat(100, rate=Decimal("-0.15"))
