"""Tests for Saudi mobile phone number validation and normalization."""

from __future__ import annotations

import pytest

from saudi_validators.data.phone import SAUDI_MOBILE_SPEC
from saudi_validators.exceptions import PhoneValidationError
from saudi_validators.phone import is_valid_mobile, normalize_mobile


@pytest.mark.parametrize(
    "raw_mobile",
    [
        "0501234567",
        "501234567",
        "+966501234567",
        "00966501234567",
        "966501234567",
        "050 123 4567",
        "(050) 123-4567",
        "+966 (50) 123-4567",
        "00966-50-123-4567",
        "٠٥٠١٢٣٤٥٦٧",  # Arabic-Indic digits
        "+٩٦٦ ٥٠ ١٢٣ ٤٥٦٧",  # Arabic-Indic with spaces
        "۰۵۰۱۲۳۴۵۶۷",  # Persian digits
        "599999999",  # Any 5 + 8 digits without operator restriction
    ],
)
def test_valid_mobile_formats(raw_mobile: str) -> None:
    assert is_valid_mobile(raw_mobile) is True
    normalized_e164 = normalize_mobile(raw_mobile)
    assert normalized_e164.startswith("+9665")
    assert len(normalized_e164) == 13


def test_normalize_mobile_output_formats() -> None:
    assert normalize_mobile("0501234567", format="e164") == "+966501234567"
    assert normalize_mobile("+966 50 123 4567", format="local") == "0501234567"
    assert normalize_mobile("501234567", format="international") == "+966 50 123 4567"
    assert normalize_mobile("٠٥٥٩٨٧٦٥٤٣", format="international") == "+966 55 987 6543"


@pytest.mark.parametrize(
    ("bad_mobile", "expected_fragment"),
    [
        ("", "must not be empty"),
        ("   --- () ", "must not be empty"),
        ("+966", "no subscriber digits"),
        ("00966", "no subscriber digits"),
        ("0", "no subscriber digits"),
        ("050123456", "exactly 9 digits"),  # too short (8 digits after 0)
        ("05012345678", "exactly 9 digits"),  # too long (10 digits after 0)
        ("50123456", "exactly 9 digits"),  # too short
        ("5012345678", "exactly 9 digits"),  # too long
        ("0111234567", "must start with '5'"),  # Riyadh landline
        ("+966111234567", "must start with '5'"),  # Riyadh landline with +966
        ("+971501234567", "country code"),  # UAE country code
        ("00971501234567", "country code"),  # UAE 00 prefix
        ("+1501234567", "country code"),  # US country code
        ("050-ABC-4567", "only digits"),  # letters
        ("05+01234567", "only digits"),  # stray '+'
    ],
)
def test_invalid_mobile_numbers(bad_mobile: str, expected_fragment: str) -> None:
    assert is_valid_mobile(bad_mobile) is False
    with pytest.raises(PhoneValidationError, match=expected_fragment):
        normalize_mobile(bad_mobile)


def test_mobile_non_string_and_invalid_format() -> None:
    assert is_valid_mobile(501234567) is False  # type: ignore[arg-type]
    with pytest.raises(PhoneValidationError, match="must be a string"):
        normalize_mobile(501234567)  # type: ignore[arg-type]

    with pytest.raises(PhoneValidationError, match="Unsupported mobile format"):
        normalize_mobile("0501234567", format="national")


def test_mobile_spec_metadata() -> None:
    assert SAUDI_MOBILE_SPEC.country_code == "966"
    assert SAUDI_MOBILE_SPEC.mobile_leading_digit == "5"
    assert SAUDI_MOBILE_SPEC.nsn_length == 9
    assert SAUDI_MOBILE_SPEC.verified_at == "2026-12-05"
    assert any("cst.gov.sa" in url for url in SAUDI_MOBILE_SPEC.sources)
