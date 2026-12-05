"""Saudi VAT registration number and standard rate specification data."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

VERIFIED_DATE = "2026-12-05"
ZATCA_VAT_SOURCE = (
    "https://zatca.gov.sa/en/E-Invoicing/Introduction/Guidelines/Documents/"
    "DEVELOPER-PORTAL-MANUAL.pdf"
)
ZATCA_ABOUT_VAT_SOURCE = "https://zatca.gov.sa/en/RulesRegulations/VAT/Pages/About-Vat.aspx"
ZATCA_VAT15_GUIDELINE_SOURCE = "https://zatca.gov.sa/ar/HelpCenter/guidelines/Documents/VAT15.pdf"


@dataclass(frozen=True)
class VATSpec:
    """Official ZATCA structural specification for Saudi VAT registration numbers."""

    length: int
    starts_with: str
    ends_with: str
    source: str
    verified_at: str


@dataclass(frozen=True)
class VATRateSpec:
    """Official ZATCA standard VAT rate specification."""

    rate: Decimal
    effective_date: date
    sources: tuple[str, ...]
    verified_at: str


VAT_SPEC = VATSpec(
    length=15,
    starts_with="3",
    ends_with="3",
    source=ZATCA_VAT_SOURCE,
    verified_at=VERIFIED_DATE,
)

VAT_STANDARD_RATE = VATRateSpec(
    rate=Decimal("0.15"),
    effective_date=date(2020, 7, 1),
    sources=(ZATCA_ABOUT_VAT_SOURCE, ZATCA_VAT15_GUIDELINE_SOURCE),
    verified_at=VERIFIED_DATE,
)
