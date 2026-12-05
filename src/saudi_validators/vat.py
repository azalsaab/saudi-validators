"""Saudi VAT registration number validation and VAT calculation (ZATCA rules)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from saudi_validators._normalize import (
    NumericInput,
    normalize_identifier,
    quantize_sar,
    to_decimal,
)
from saudi_validators.data.vat import VAT_SPEC, VAT_STANDARD_RATE
from saudi_validators.exceptions import CalculationError, VATValidationError


@dataclass(frozen=True)
class VATCalculationResult:
    """Breakdown of a VAT calculation in SAR (rounded to halalas)."""

    net_amount: Decimal
    vat_amount: Decimal
    gross_amount: Decimal
    rate: Decimal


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


def _resolve_vat_rate(rate: NumericInput | None) -> Decimal:
    if rate is None:
        return VAT_STANDARD_RATE.rate
    try:
        resolved = to_decimal(rate, "rate")
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc
    if resolved < 0:
        raise CalculationError("rate must be >= 0.")
    return resolved


def add_vat(
    amount: NumericInput,
    rate: NumericInput | None = None,
) -> VATCalculationResult:
    """Add Saudi VAT to a net (pre-tax) amount.

    Uses ``Decimal`` arithmetic rounded to 2 decimal places (halalas) via
    ``ROUND_HALF_UP``. Defaults to the official ZATCA standard rate (15%).

    Args:
        amount: Pre-tax (net) amount in SAR (must be >= 0).
        rate: Optional VAT rate as a decimal fraction (defaults to ``Decimal("0.15")``).

    Returns:
        VATCalculationResult with ``net_amount``, ``vat_amount``, ``gross_amount``,
        and ``rate``, where ``net_amount + vat_amount == gross_amount``.

    Raises:
        CalculationError: If ``amount`` or ``rate`` is negative or invalid.
    """
    try:
        raw_amount = to_decimal(amount, "amount")
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc

    if raw_amount < 0:
        raise CalculationError("amount must be >= 0.")

    vat_rate = _resolve_vat_rate(rate)
    net = quantize_sar(raw_amount)
    vat = quantize_sar(net * vat_rate)
    gross = net + vat

    return VATCalculationResult(
        net_amount=net,
        vat_amount=vat,
        gross_amount=gross,
        rate=vat_rate,
    )


def extract_vat(
    gross_amount: NumericInput,
    rate: NumericInput | None = None,
) -> VATCalculationResult:
    """Extract Saudi VAT from a VAT-inclusive (gross) amount.

    Uses the official ZATCA extraction formula:
    ``vat_amount = gross_amount * rate / (1 + rate)``, rounded to 2 decimal
    places (halalas) via ``ROUND_HALF_UP``, with ``net_amount = gross_amount - vat_amount``
    so that ``net_amount + vat_amount == gross_amount`` exactly.

    Args:
        gross_amount: VAT-inclusive total amount in SAR (must be >= 0).
        rate: Optional VAT rate as a decimal fraction (defaults to ``Decimal("0.15")``).

    Returns:
        VATCalculationResult with ``net_amount``, ``vat_amount``, ``gross_amount``,
        and ``rate``.

    Raises:
        CalculationError: If ``gross_amount`` or ``rate`` is negative or invalid.
    """
    try:
        raw_gross = to_decimal(gross_amount, "gross_amount")
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc

    if raw_gross < 0:
        raise CalculationError("gross_amount must be >= 0.")

    vat_rate = _resolve_vat_rate(rate)
    gross = quantize_sar(raw_gross)
    vat = quantize_sar((gross * vat_rate) / (Decimal("1") + vat_rate))
    net = gross - vat

    return VATCalculationResult(
        net_amount=net,
        vat_amount=vat,
        gross_amount=gross,
        rate=vat_rate,
    )
