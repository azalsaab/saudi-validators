"""Saudi VAT registration number validation (ZATCA rules)."""

from __future__ import annotations

from saudi_validators._normalize import normalize_identifier
from saudi_validators.data.vat import VAT_SPEC
from saudi_validators.exceptions import VATValidationError


def validate_vat(vat_number: str) -> str:
    """Validate and normalize a Saudi VAT registration number.

    Follows the official ZATCA rule only:
    - Exactly 15 digits
    - Starts with '3'
    - Ends with '3'

    Accepts spaces, hyphens, and Arabic-Indic (٠-٩) or Persian (۰-۹) digits.
    No unofficial check-digit algorithm or trailing '03' constraint is applied.

    Args:
        vat_number: Raw Saudi VAT registration number string.

    Returns:
        Normalized 15-digit ASCII VAT registration number.

    Raises:
        VATValidationError: If the VAT number does not satisfy ZATCA rules.
    """
    if not isinstance(vat_number, str):
        raise VATValidationError("VAT number must be a string.")

    cleaned = normalize_identifier(vat_number)
    if not cleaned:
        raise VATValidationError("VAT number must not be empty.")

    if not all("0" <= ch <= "9" for ch in cleaned):
        raise VATValidationError("VAT number must contain only digits.")

    if len(cleaned) != VAT_SPEC.length:
        raise VATValidationError(
            f"Saudi VAT number must be exactly {VAT_SPEC.length} digits long, "
            f"got {len(cleaned)}."
        )

    if not cleaned.startswith(VAT_SPEC.starts_with):
        raise VATValidationError(
            f"Saudi VAT number must start with '{VAT_SPEC.starts_with}'."
        )

    if not cleaned.endswith(VAT_SPEC.ends_with):
        raise VATValidationError(
            f"Saudi VAT number must end with '{VAT_SPEC.ends_with}'."
        )

    return cleaned


def is_valid_vat(vat_number: str) -> bool:
    """Return True if the input is a valid Saudi VAT registration number, otherwise False."""
    try:
        validate_vat(vat_number)
    except VATValidationError:
        return False
    return True
