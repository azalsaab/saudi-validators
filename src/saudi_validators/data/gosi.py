"""GOSI contribution rates, caps, and phased new-system schedule data."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Generic, TypeVar

T = TypeVar("T")

VERIFIED_DATE = "2026-12-05"
GOSI_BUSINESS_JOURNEY_SOURCE = "https://awareness.gosi.gov.sa/businessJourney.html"
GOSI_CONTRIBUTIONS_PDF_SOURCE = "https://awareness.gosi.gov.sa/pdf/Contributions.pdf"
GOSI_NEW_SYSTEM_SOURCE = "https://beta.gosi.gov.sa/new-system"


@dataclass(frozen=True)
class SourcedValue(Generic[T]):
    """A single regulatory value paired with its primary source URLs and verification date."""

    value: T
    sources: tuple[str, ...]
    verified_at: str
    note: str | None = None


@dataclass(frozen=True)
class GOSIRateBracket:
    """Date-bounded annuities contribution rates under the new GOSI system."""

    start_date: date
    end_date: date | None
    employee_rate: Decimal
    employer_rate: Decimal
    sources: tuple[str, ...]
    verified_at: str
    note: str | None = None


@dataclass(frozen=True)
class GOSIRateSchedule:
    """Complete set of GOSI contribution parameters."""

    max_contributory_wage: SourcedValue[Decimal]
    new_system_effective_date: SourcedValue[date]
    saned_employee_rate: SourcedValue[Decimal]
    saned_employer_rate: SourcedValue[Decimal]
    occupational_hazards_employer_rate: SourcedValue[Decimal]
    legacy_annuities_employee_rate: SourcedValue[Decimal]
    legacy_annuities_employer_rate: SourcedValue[Decimal]
    new_system_annuities_schedule: tuple[GOSIRateBracket, ...]


_GOSI_ALL_SOURCES = (
    GOSI_BUSINESS_JOURNEY_SOURCE,
    GOSI_CONTRIBUTIONS_PDF_SOURCE,
    GOSI_NEW_SYSTEM_SOURCE,
)

GOSI_MAX_CONTRIBUTORY_WAGE = SourcedValue(
    value=Decimal("45000"),
    sources=(GOSI_BUSINESS_JOURNEY_SOURCE, GOSI_CONTRIBUTIONS_PDF_SOURCE),
    verified_at=VERIFIED_DATE,
)

GOSI_NEW_SYSTEM_EFFECTIVE_DATE = SourcedValue(
    value=date(2024, 7, 3),
    sources=(GOSI_NEW_SYSTEM_SOURCE,),
    verified_at=VERIFIED_DATE,
)

_DERIVED_INCREMENT_NOTE = (
    "Post-2025 rate derived from the official 0.5% annual increase rule per side; "
    "verify against current GOSI announcements."
)

GOSI_NEW_SYSTEM_ANNUITIES_SCHEDULE: tuple[GOSIRateBracket, ...] = (
    GOSIRateBracket(
        start_date=date(2024, 7, 3),
        end_date=date(2025, 6, 30),
        employee_rate=Decimal("0.09"),
        employer_rate=Decimal("0.09"),
        sources=(GOSI_NEW_SYSTEM_SOURCE, GOSI_CONTRIBUTIONS_PDF_SOURCE),
        verified_at=VERIFIED_DATE,
    ),
    GOSIRateBracket(
        start_date=date(2025, 7, 1),
        end_date=date(2026, 6, 30),
        employee_rate=Decimal("0.095"),
        employer_rate=Decimal("0.095"),
        sources=(GOSI_NEW_SYSTEM_SOURCE,),
        verified_at=VERIFIED_DATE,
        note=_DERIVED_INCREMENT_NOTE,
    ),
    GOSIRateBracket(
        start_date=date(2026, 7, 1),
        end_date=date(2027, 6, 30),
        employee_rate=Decimal("0.10"),
        employer_rate=Decimal("0.10"),
        sources=(GOSI_NEW_SYSTEM_SOURCE,),
        verified_at=VERIFIED_DATE,
        note=_DERIVED_INCREMENT_NOTE,
    ),
    GOSIRateBracket(
        start_date=date(2027, 7, 1),
        end_date=date(2028, 6, 30),
        employee_rate=Decimal("0.105"),
        employer_rate=Decimal("0.105"),
        sources=(GOSI_NEW_SYSTEM_SOURCE,),
        verified_at=VERIFIED_DATE,
        note=_DERIVED_INCREMENT_NOTE,
    ),
    GOSIRateBracket(
        start_date=date(2028, 7, 1),
        end_date=None,
        employee_rate=Decimal("0.11"),
        employer_rate=Decimal("0.11"),
        sources=(GOSI_NEW_SYSTEM_SOURCE,),
        verified_at=VERIFIED_DATE,
        note=_DERIVED_INCREMENT_NOTE,
    ),
)

GOSI_RATES = GOSIRateSchedule(
    max_contributory_wage=GOSI_MAX_CONTRIBUTORY_WAGE,
    new_system_effective_date=GOSI_NEW_SYSTEM_EFFECTIVE_DATE,
    saned_employee_rate=SourcedValue(
        value=Decimal("0.0075"),
        sources=_GOSI_ALL_SOURCES,
        verified_at=VERIFIED_DATE,
    ),
    saned_employer_rate=SourcedValue(
        value=Decimal("0.0075"),
        sources=_GOSI_ALL_SOURCES,
        verified_at=VERIFIED_DATE,
    ),
    occupational_hazards_employer_rate=SourcedValue(
        value=Decimal("0.02"),
        sources=_GOSI_ALL_SOURCES,
        verified_at=VERIFIED_DATE,
    ),
    legacy_annuities_employee_rate=SourcedValue(
        value=Decimal("0.09"),
        sources=(GOSI_BUSINESS_JOURNEY_SOURCE, GOSI_CONTRIBUTIONS_PDF_SOURCE),
        verified_at=VERIFIED_DATE,
    ),
    legacy_annuities_employer_rate=SourcedValue(
        value=Decimal("0.09"),
        sources=(GOSI_BUSINESS_JOURNEY_SOURCE, GOSI_CONTRIBUTIONS_PDF_SOURCE),
        verified_at=VERIFIED_DATE,
    ),
    new_system_annuities_schedule=GOSI_NEW_SYSTEM_ANNUITIES_SCHEDULE,
)
