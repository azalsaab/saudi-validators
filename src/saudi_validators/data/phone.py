"""Saudi mobile numbering specification data."""

from __future__ import annotations

from dataclasses import dataclass

VERIFIED_DATE = "2026-12-05"
CST_NNP_PAGE_SOURCE = (
    "https://www.cst.gov.sa/en/regulations-and-licenses/regulations/Document-1573"
)
CST_NNP_PDF_SOURCE = (
    "https://www.cst.gov.sa/-/media/cst-website-app/data/media/files/National-Numbering-Plan.ashx"
)


@dataclass(frozen=True)
class MobileSpec:
    """Structural specification for Saudi mobile phone numbers."""

    country_code: str
    national_prefix: str
    mobile_leading_digit: str
    nsn_length: int
    sources: tuple[str, ...]
    verified_at: str
    note: str


SAUDI_MOBILE_SPEC = MobileSpec(
    country_code="966",
    national_prefix="0",
    mobile_leading_digit="5",
    nsn_length=9,
    sources=(CST_NNP_PAGE_SOURCE, CST_NNP_PDF_SOURCE),
    verified_at=VERIFIED_DATE,
    note=(
        "Validates the 9-digit national mobile structure (leading '5' followed by 8 digits) "
        "without restricting operator prefixes."
    ),
)
