"""Reference data tables and regulatory rate schedules with source metadata."""

from __future__ import annotations

from saudi_validators.data.banks import (
    IBAN_SPEC,
    SAUDI_BANKS,
    BankInfo,
    IBANSpec,
)
from saudi_validators.data.fees import (
    FEE_PRESETS,
    FeePreset,
    FeeTier,
)
from saudi_validators.data.gosi import (
    GOSI_MAX_CONTRIBUTORY_WAGE,
    GOSI_NEW_SYSTEM_ANNUITIES_SCHEDULE,
    GOSI_NEW_SYSTEM_EFFECTIVE_DATE,
    GOSI_RATES,
    GOSIRateBracket,
    GOSIRateSchedule,
    SourcedValue,
)
from saudi_validators.data.phone import (
    SAUDI_MOBILE_SPEC,
    MobileSpec,
)
from saudi_validators.data.vat import (
    VAT_SPEC,
    VAT_STANDARD_RATE,
    VATRateSpec,
    VATSpec,
)

__all__ = [
    "BankInfo",
    "FEE_PRESETS",
    "FeePreset",
    "FeeTier",
    "GOSI_MAX_CONTRIBUTORY_WAGE",
    "GOSI_NEW_SYSTEM_ANNUITIES_SCHEDULE",
    "GOSI_NEW_SYSTEM_EFFECTIVE_DATE",
    "GOSI_RATES",
    "GOSIRateBracket",
    "GOSIRateSchedule",
    "IBAN_SPEC",
    "IBANSpec",
    "MobileSpec",
    "SAUDI_BANKS",
    "SAUDI_MOBILE_SPEC",
    "SourcedValue",
    "VAT_SPEC",
    "VAT_STANDARD_RATE",
    "VATRateSpec",
    "VATSpec",
]
