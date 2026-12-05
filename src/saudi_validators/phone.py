"""Saudi mobile phone number validation and normalization."""

from __future__ import annotations

from saudi_validators._normalize import _DIGIT_TRANSLATION
from saudi_validators.data.phone import SAUDI_MOBILE_SPEC
from saudi_validators.exceptions import PhoneValidationError

_SUPPORTED_FORMATS = ("e164", "local", "international")


def _extract_nsn(value: str) -> str:
    """Validate a Saudi mobile number and return its 9-digit NSN (5XXXXXXXX)."""
    if not isinstance(value, str):
        raise PhoneValidationError("Mobile number must be a string.")

    translated = value.translate(_DIGIT_TRANSLATION)
    cleaned = "".join(
        ch
        for ch in translated
        if not ch.isspace() and ch not in {"-", "\u2013", "\u2014", "(", ")"}
    )

    if not cleaned:
        raise PhoneValidationError("Mobile number must not be empty.")

    has_plus = cleaned.startswith("+")
    body = cleaned[1:] if has_plus else cleaned

    if not body or not all("0" <= ch <= "9" for ch in body):
        raise PhoneValidationError(
            "Mobile number must contain only digits (with optional leading '+')."
        )

    cc = SAUDI_MOBILE_SPEC.country_code

    if has_plus:
        if not body.startswith(cc):
            raise PhoneValidationError(
                f"Expected Saudi country code '+{cc}', got '+{body[:3]}'."
            )
        nsn = body[len(cc) :]
    elif body.startswith("00"):
        rest = body[2:]
        if not rest.startswith(cc):
            raise PhoneValidationError(
                f"Expected Saudi country code '00{cc}', got '00{rest[:3]}'."
            )
        nsn = rest[len(cc) :]
    elif body.startswith(cc) and len(body) > SAUDI_MOBILE_SPEC.nsn_length:
        nsn = body[len(cc) :]
    elif body.startswith(SAUDI_MOBILE_SPEC.national_prefix):
        nsn = body[len(SAUDI_MOBILE_SPEC.national_prefix) :]
    else:
        nsn = body

    if not nsn:
        raise PhoneValidationError("Mobile number has no subscriber digits after the prefix.")

    if not nsn.startswith(SAUDI_MOBILE_SPEC.mobile_leading_digit):
        raise PhoneValidationError(
            f"Saudi mobile number must start with '{SAUDI_MOBILE_SPEC.mobile_leading_digit}' "
            f"after the country/trunk prefix, got '{nsn[:2]}'."
        )

    if len(nsn) != SAUDI_MOBILE_SPEC.nsn_length:
        raise PhoneValidationError(
            f"Saudi mobile number must be exactly {SAUDI_MOBILE_SPEC.nsn_length} digits "
            f"(5 + 8 digits), got {len(nsn)}."
        )

    return nsn


def is_valid_mobile(value: str) -> bool:
    """Return True if the input is a valid Saudi mobile number, otherwise False."""
    try:
        _extract_nsn(value)
    except PhoneValidationError:
        return False
    return True


def normalize_mobile(value: str, format: str = "e164") -> str:
    """Validate and format a Saudi mobile phone number.

    Accepted input forms (with optional spaces, hyphens, parentheses, and
    Arabic-Indic or Persian digits):
        - ``05XXXXXXXX``
        - ``5XXXXXXXX``
        - ``+9665XXXXXXXX``
        - ``009665XXXXXXXX``
        - ``9665XXXXXXXX``

    Supported output formats:
        - ``"e164"`` (default): ``+9665XXXXXXXX``
        - ``"local"``: ``05XXXXXXXX``
        - ``"international"``: ``+966 5X XXX XXXX``

    Args:
        value: Raw Saudi mobile phone number string.
        format: Desired output format (``"e164"``, ``"local"``, or ``"international"``).

    Returns:
        Formatted Saudi mobile phone number string.

    Raises:
        PhoneValidationError: If the mobile number is invalid or ``format`` is unsupported.
    """
    if format not in _SUPPORTED_FORMATS:
        supported = ", ".join(repr(f) for f in _SUPPORTED_FORMATS)
        raise PhoneValidationError(
            f"Unsupported mobile format {format!r}. Expected one of: {supported}."
        )

    nsn = _extract_nsn(value)
    cc = SAUDI_MOBILE_SPEC.country_code

    if format == "e164":
        return f"+{cc}{nsn}"
    if format == "local":
        return f"{SAUDI_MOBILE_SPEC.national_prefix}{nsn}"
    return f"+{cc} {nsn[0:2]} {nsn[2:5]} {nsn[5:9]}"
