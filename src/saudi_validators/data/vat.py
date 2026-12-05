"""Saudi VAT registration number specification data."""

from __future__ import annotations

from dataclasses import dataclass

VERIFIED_DATE = "2026-12-05"
ZATCA_VAT_SOURCE = "ZATCA (Zakat, Tax and Customs Authority) - https://zatca.gov.sa/"


@dataclass(frozen=True)
class VATSpec:
    """Official ZATCA structural specification for Saudi VAT registration numbers."""

    length: int
    starts_with: str
    ends_with: str
    source: str
    verified_at: str


VAT_SPEC = VATSpec(
    length=15,
    starts_with="3",
    ends_with="3",
    source=ZATCA_VAT_SOURCE,
    verified_at=VERIFIED_DATE,
)
