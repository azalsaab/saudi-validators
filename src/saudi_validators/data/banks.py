"""Saudi IBAN specification and bank code registry data."""

from __future__ import annotations

from dataclasses import dataclass

VERIFIED_DATE = "2026-12-05"
ANB_BANKS_SOURCE = "https://developer.anb.com.sa/apis/api/bulk-payment"
SWIFT_IBAN_REGISTRY_SOURCE = "SWIFT IBAN Registry (SA: 24 chars, 2!n bank code + 18!c account)"


@dataclass(frozen=True)
class IBANSpec:
    """Structural specification for Saudi Arabia (SA) IBANs."""

    country_code: str
    length: int
    check_digits_length: int
    bank_code_length: int
    account_number_length: int
    official_example: str
    source: str
    verified_at: str


IBAN_SPEC = IBANSpec(
    country_code="SA",
    length=24,
    check_digits_length=2,
    bank_code_length=2,
    account_number_length=18,
    official_example="SA0380000000608010167519",
    source=SWIFT_IBAN_REGISTRY_SOURCE,
    verified_at=VERIFIED_DATE,
)


@dataclass(frozen=True)
class BankInfo:
    """Metadata for a Saudi bank identified by its 2-digit IBAN bank code."""

    code: str
    name_en: str
    name_ar: str
    bic: str
    source: str
    verified_at: str


def _bank(code: str, name_en: str, name_ar: str, bic: str) -> tuple[str, BankInfo]:
    return (
        code,
        BankInfo(
            code=code,
            name_en=name_en,
            name_ar=name_ar,
            bic=bic,
            source=ANB_BANKS_SOURCE,
            verified_at=VERIFIED_DATE,
        ),
    )


SAUDI_BANKS: dict[str, BankInfo] = dict(
    [
        _bank("01", "Saudi Central Bank (SAMA)", "البنك المركزي السعودي", "SAMASARI"),
        _bank("05", "Alinma Bank", "مصرف الإنماء", "INMASARI"),
        _bank("10", "Saudi National Bank", "البنك الأهلي السعودي", "NCBKSAJE"),
        _bank("15", "Bank Albilad", "بنك البلاد", "ALBISARI"),
        _bank("20", "Riyad Bank", "بنك الرياض", "RIBLSARI"),
        _bank("30", "Arab National Bank", "البنك العربي الوطني", "ARNBSARI"),
        _bank("36", "D360 Bank", "بنك دال ثلاثمائة وستون", "DBAKSARI"),
        _bank("45", "Saudi Awwal Bank (SAB)", "البنك السعودي الأول", "SABBSARI"),
        _bank("60", "Bank AlJazira", "بنك الجزيرة", "BJAZSAJE"),
        _bank("65", "Saudi Investment Bank", "البنك السعودي للاستثمار", "SIBCSARI"),
        _bank("71", "National Bank of Bahrain", "بنك البحرين الوطني", "NBOBSARI"),
        _bank("72", "Qatar National Bank", "بنك قطر الوطني", "QNBASARI"),
        _bank("73", "First Abu Dhabi Bank", "بنك أبوظبي الأول", "FABMSARI"),
        _bank("75", "National Bank of Kuwait", "بنك الكويت الوطني", "NBOKSAJE"),
        _bank("76", "Bank Muscat", "بنك مسقط", "BMUSSARI"),
        _bank("78", "STC Bank", "بنك إس تي سي", "STCJSARI"),
        _bank("79", "National Bank of Iraq", "بنك العراق الوطني", "NBIQSARI"),
        _bank("80", "Al Rajhi Bank", "مصرف الراجحي", "RJHISARI"),
        _bank("81", "Deutsche Bank", "دويتشه بنك", "DEUTSARI"),
        _bank("84", "T.C. Ziraat Bankasi", "بنك زراعات", "TCZBSARI"),
        _bank("85", "BNP Paribas Saudi Arabia", "بي إن بي باريبا", "BNPASARI"),
        _bank("86", "JPMorgan Chase Bank, Riyadh", "جي بي مورغان تشيس", "CHASSARI"),
        _bank("88", "MUFG Bank", "بنك إم يو إف جي", "BOTKSARI"),
        _bank("89", "Credit Suisse", "كريدي سويس", "CRESSARY"),
        _bank("90", "Gulf International Bank", "بنك الخليج الدولي", "GULFSARI"),
        _bank("91", "Standard Chartered Bank", "بنك ستاندرد تشارترد", "SCBLSAR2"),
        _bank("92", "Sohar International Bank", "بنك صحار الدولي", "BSHRSARI"),
        _bank("93", "Vision Bank", "بنك فيجن", "VIIOSARI"),
        _bank("95", "Emirates NBD", "بنك الإمارات دبي الوطني", "EBILSARI"),
    ]
)
