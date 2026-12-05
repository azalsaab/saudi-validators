"""Saudi IBAN validation, formatting, and bank identification."""

from __future__ import annotations

from saudi_validators._normalize import normalize_identifier
from saudi_validators.data.banks import IBAN_SPEC, SAUDI_BANKS, BankInfo
from saudi_validators.exceptions import IBANValidationError


def _is_ascii_digits(value: str) -> bool:
    return bool(value) and all("0" <= ch <= "9" for ch in value)


def _is_ascii_alnum_upper(value: str) -> bool:
    return bool(value) and all(("0" <= ch <= "9") or ("A" <= ch <= "Z") for ch in value)


def _passes_mod97_10(iban: str) -> bool:
    """Verify an IBAN using the ISO 7064 MOD 97-10 checksum algorithm."""
    rearranged = iban[4:] + iban[:4]
    expanded = "".join(str(ord(ch) - 55) if "A" <= ch <= "Z" else ch for ch in rearranged)
    return int(expanded) % 97 == 1


def validate_iban(iban: str) -> str:
    """Validate and normalize a Saudi IBAN.

    Accepts spaces, hyphens, and Arabic-Indic (٠-٩) or Persian (۰-۹) digits.
    An IBAN with a valid structure and MOD 97-10 checksum is considered valid
    even if its 2-digit bank code is not listed in the known bank table.

    Args:
        iban: Raw Saudi IBAN string.

    Returns:
        Normalized 24-character uppercase Saudi IBAN without spaces or hyphens.

    Raises:
        IBANValidationError: If the IBAN fails any structural or checksum check.
    """
    if not isinstance(iban, str):
        raise IBANValidationError("IBAN must be a string.")

    cleaned = normalize_identifier(iban).upper()
    if not cleaned:
        raise IBANValidationError("IBAN must not be empty.")

    if not cleaned.startswith(IBAN_SPEC.country_code):
        raise IBANValidationError(
            f"Saudi IBAN must start with '{IBAN_SPEC.country_code}', "
            f"got '{cleaned[:2]}'."
        )

    if len(cleaned) != IBAN_SPEC.length:
        raise IBANValidationError(
            f"Saudi IBAN must be exactly {IBAN_SPEC.length} characters long, "
            f"got {len(cleaned)}."
        )

    check_digits = cleaned[2:4]
    if not _is_ascii_digits(check_digits):
        raise IBANValidationError(
            f"IBAN check digits (positions 3-4) must be numeric, got '{check_digits}'."
        )

    bank_code = cleaned[4:6]
    if not _is_ascii_digits(bank_code):
        raise IBANValidationError(
            f"IBAN bank code (positions 5-6) must be 2 digits, got '{bank_code}'."
        )

    account_number = cleaned[6:24]
    if not _is_ascii_alnum_upper(account_number):
        raise IBANValidationError(
            "IBAN account number (positions 7-24) must contain only ASCII letters and digits."
        )

    if not _passes_mod97_10(cleaned):
        raise IBANValidationError("IBAN failed ISO 7064 MOD 97-10 checksum validation.")

    return cleaned


def is_valid_iban(iban: str) -> bool:
    """Return True if the input is a valid Saudi IBAN, otherwise False."""
    try:
        validate_iban(iban)
    except IBANValidationError:
        return False
    return True


def get_iban_bank(iban: str) -> BankInfo | None:
    """Return the BankInfo for a valid Saudi IBAN, or None if invalid or unknown.

    Args:
        iban: Raw or normalized Saudi IBAN string.

    Returns:
        Matching BankInfo from the ANB bank table, or None if the IBAN is
        invalid or its 2-digit bank code is not in the table.
    """
    try:
        cleaned = validate_iban(iban)
    except IBANValidationError:
        return None
    bank_code = cleaned[4:6]
    return SAUDI_BANKS.get(bank_code)


def format_iban(iban: str) -> str:
    """Validate a Saudi IBAN and format it into space-separated groups of 4 characters."""
    cleaned = validate_iban(iban)
    return " ".join(cleaned[i : i + 4] for i in range(0, len(cleaned), 4))
