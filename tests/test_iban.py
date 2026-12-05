"""Tests for Saudi IBAN validation, bank lookup, and formatting."""

from __future__ import annotations

import pytest

from saudi_validators.data.banks import IBAN_SPEC, SAUDI_BANKS
from saudi_validators.exceptions import IBANValidationError
from saudi_validators.iban import format_iban, get_iban_bank, is_valid_iban, validate_iban

OFFICIAL_SWIFT_IBAN = "SA0380000000608010167519"


def _make_valid_sa_iban(bank_code: str, account: str) -> str:
    """Compute a valid Saudi IBAN using ISO 7064 MOD 97-10 for test fixtures."""
    rearranged = f"{bank_code}{account}SA00"
    expanded = "".join(str(ord(ch) - 55) if "A" <= ch <= "Z" else ch for ch in rearranged)
    check = 98 - (int(expanded) % 97)
    return f"SA{check:02d}{bank_code}{account}"


def test_official_swift_example_valid() -> None:
    assert is_valid_iban(OFFICIAL_SWIFT_IBAN) is True
    assert validate_iban(OFFICIAL_SWIFT_IBAN) == OFFICIAL_SWIFT_IBAN
    assert IBAN_SPEC.official_example == OFFICIAL_SWIFT_IBAN


def test_iban_normalization_spaces_hyphens_lowercase_and_arabic_digits() -> None:
    spaced = "sa03 8000-0000 6080-1016 7519"
    assert validate_iban(spaced) == OFFICIAL_SWIFT_IBAN

    arabic_indic = "SA٠٣ ٨٠٠٠ ٠٠٠٠ ٦٠٨٠ ١٠١٦ ٧٥١٩"
    assert validate_iban(arabic_indic) == OFFICIAL_SWIFT_IBAN

    persian = "SA۰۳ ۸۰۰۰ ۰۰۰۰ ۶۰۸۰ ۱۰۱۶ ۷۵۱۹"
    assert validate_iban(persian) == OFFICIAL_SWIFT_IBAN


def test_iban_alphanumeric_account_number_valid() -> None:
    iban = _make_valid_sa_iban("10", "ABCD00001234567890")
    assert is_valid_iban(iban) is True
    assert validate_iban(iban) == iban
    bank = get_iban_bank(iban)
    assert bank is not None
    assert bank.code == "10"
    assert bank.name_en == "Saudi National Bank"


def test_iban_valid_with_unknown_bank_code() -> None:
    iban = _make_valid_sa_iban("99", "000000123456789012")
    assert is_valid_iban(iban) is True
    assert validate_iban(iban) == iban
    assert get_iban_bank(iban) is None


def test_get_iban_bank_known_and_invalid() -> None:
    bank = get_iban_bank(OFFICIAL_SWIFT_IBAN)
    assert bank is not None
    assert bank.code == "80"
    assert bank.name_en == "Al Rajhi Bank"
    assert bank.name_ar == "مصرف الراجحي"
    assert bank.bic == "RJHISARI"
    assert bank.verified_at == "2026-12-05"

    assert get_iban_bank("SA0080000000608010167519") is None
    assert get_iban_bank("not-an-iban") is None


def test_bank_table_exact_count_and_metadata() -> None:
    assert len(SAUDI_BANKS) == 29
    for code, info in SAUDI_BANKS.items():
        assert len(code) == 2
        assert info.code == code
        assert info.source == "https://developer.anb.com.sa/apis/api/bulk-payment"
        assert info.verified_at == "2026-12-05"


def test_format_iban() -> None:
    assert format_iban(OFFICIAL_SWIFT_IBAN) == "SA03 8000 0000 6080 1016 7519"
    assert format_iban("sa03-8000-0000-6080-1016-7519") == "SA03 8000 0000 6080 1016 7519"
    with pytest.raises(IBANValidationError):
        format_iban("SA0080000000608010167519")


@pytest.mark.parametrize(
    ("bad_iban", "expected_fragment"),
    [
        ("", "must not be empty"),
        ("   ", "must not be empty"),
        ("AE0380000000608010167519", "must start with 'SA'"),
        ("SA038000000060801016751", "exactly 24 characters"),
        ("SA03800000006080101675190", "exactly 24 characters"),
        ("SAXX80000000608010167519", "check digits"),
        ("SA03AB000000608010167519", "bank code"),
        ("SA03800000006080101675!9", "account number"),
        ("SA0480000000608010167519", "MOD 97-10"),
    ],
)
def test_iban_invalid_cases(bad_iban: str, expected_fragment: str) -> None:
    assert is_valid_iban(bad_iban) is False
    with pytest.raises(IBANValidationError, match=expected_fragment):
        validate_iban(bad_iban)


def test_iban_non_string_rejected() -> None:
    assert is_valid_iban(12345) is False  # type: ignore[arg-type]
    with pytest.raises(IBANValidationError, match="must be a string"):
        validate_iban(12345)  # type: ignore[arg-type]
