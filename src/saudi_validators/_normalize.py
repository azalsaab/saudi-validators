"""Internal input normalization and Decimal conversion helpers."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Union

NumericInput = Union[Decimal, int, float, str]

# Translation table mapping Arabic-Indic (U+0660-U+0669) and
# Extended Arabic-Indic / Persian (U+06F0-U+06F9) digits to ASCII digits.
_DIGIT_TRANSLATION = str.maketrans(
    "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹",
    "01234567890123456789",
)

_TWO_DECIMAL_PLACES = Decimal("0.01")


def normalize_identifier(value: str) -> str:
    """Convert Arabic/Persian digits to ASCII and strip whitespace and hyphens."""
    translated = value.translate(_DIGIT_TRANSLATION)
    return "".join(
        ch for ch in translated if not ch.isspace() and ch not in {"-", "\u2013", "\u2014"}
    )


def to_decimal(value: NumericInput, name: str) -> Decimal:
    """Convert a numeric input to a finite Decimal, raising ValueError on invalid values."""
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number, not bool.")
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, int):
        result = Decimal(value)
    elif isinstance(value, float):
        result = Decimal(str(value))
    elif isinstance(value, str):
        cleaned = value.strip().translate(_DIGIT_TRANSLATION)
        try:
            result = Decimal(cleaned)
        except InvalidOperation as exc:
            raise ValueError(f"{name} is not a valid decimal number: {value!r}") from exc
    else:
        raise ValueError(f"{name} must be a Decimal, int, float, or numeric string.")

    if not result.is_finite():
        raise ValueError(f"{name} must be a finite number.")
    return result


def quantize_sar(value: Decimal) -> Decimal:
    """Round a SAR amount to two decimal places (halalas) using ROUND_HALF_UP."""
    return value.quantize(_TWO_DECIMAL_PLACES, rounding=ROUND_HALF_UP)
