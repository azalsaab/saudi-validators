"""Saudi data validation and business calculators."""

from __future__ import annotations

from saudi_validators.business import (
    break_even_revenue,
    break_even_units,
    net_profit,
    profit_margin,
)
from saudi_validators.data import (
    FEE_PRESETS,
    GOSI_RATES,
    IBAN_SPEC,
    SAUDI_BANKS,
    SAUDI_MOBILE_SPEC,
    VAT_SPEC,
    VAT_STANDARD_RATE,
    BankInfo,
    FeePreset,
    FeeTier,
    MobileSpec,
    VATRateSpec,
)
from saudi_validators.exceptions import (
    CalculationError,
    IBANValidationError,
    PhoneValidationError,
    SaudiValidatorError,
    VATValidationError,
)
from saudi_validators.fees import (
    PaymentFeeResult,
    calculate_payment_fee,
    calculate_preset_fee,
)
from saudi_validators.gosi import GOSIResult, calculate_gosi
from saudi_validators.hijri import HijriDate, format_hijri, to_gregorian, to_hijri
from saudi_validators.iban import format_iban, get_iban_bank, is_valid_iban, validate_iban
from saudi_validators.phone import is_valid_mobile, normalize_mobile
from saudi_validators.vat import (
    VATCalculationResult,
    add_vat,
    extract_vat,
    is_valid_vat,
    validate_vat,
)

__version__ = "0.2.0"

__all__ = [
    "__version__",
    "BankInfo",
    "CalculationError",
    "FEE_PRESETS",
    "FeePreset",
    "FeeTier",
    "GOSIResult",
    "GOSI_RATES",
    "HijriDate",
    "IBANValidationError",
    "IBAN_SPEC",
    "MobileSpec",
    "PaymentFeeResult",
    "PhoneValidationError",
    "SAUDI_BANKS",
    "SAUDI_MOBILE_SPEC",
    "SaudiValidatorError",
    "VATCalculationResult",
    "VATRateSpec",
    "VATValidationError",
    "VAT_SPEC",
    "VAT_STANDARD_RATE",
    "add_vat",
    "break_even_revenue",
    "break_even_units",
    "calculate_gosi",
    "calculate_payment_fee",
    "calculate_preset_fee",
    "extract_vat",
    "format_hijri",
    "format_iban",
    "get_iban_bank",
    "is_valid_iban",
    "is_valid_mobile",
    "is_valid_vat",
    "net_profit",
    "normalize_mobile",
    "profit_margin",
    "to_gregorian",
    "to_hijri",
    "validate_iban",
    "validate_vat",
]
