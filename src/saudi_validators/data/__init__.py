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
from saudi_validators.data.vat import (
    VAT_SPEC,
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
    "SAUDI_BANKS",
    "SourcedValue",
    "VAT_SPEC",
    "VATSpec",
]
