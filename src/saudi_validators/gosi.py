"""GOSI (General Organization for Social Insurance) contribution calculator."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from saudi_validators._normalize import NumericInput, quantize_sar, to_decimal
from saudi_validators.data.gosi import GOSI_RATES
from saudi_validators.exceptions import CalculationError


@dataclass(frozen=True)
class GOSIResult:
    """Breakdown of monthly GOSI contributions in SAR (rounded to halalas)."""

    contributory_wage: Decimal
    employee_annuities: Decimal
    employer_annuities: Decimal
    employee_saned: Decimal
    employer_saned: Decimal
    employer_occupational_hazards: Decimal
    employee_total: Decimal
    employer_total: Decimal
    total: Decimal
    employee_rate: Decimal
    employer_rate: Decimal
    calculation_date: date


def _get_new_system_annuities_rates(calculation_date: date) -> tuple[Decimal, Decimal]:
    effective_date = GOSI_RATES.new_system_effective_date.value
    if calculation_date < effective_date:
        raise CalculationError(
            f"New GOSI system took effect on {effective_date.isoformat()}; "
            f"cannot calculate new-system rates for {calculation_date.isoformat()}."
        )

    for bracket in GOSI_RATES.new_system_annuities_schedule:
        if calculation_date >= bracket.start_date and (
            bracket.end_date is None or calculation_date <= bracket.end_date
        ):
            return bracket.employee_rate, bracket.employer_rate

    raise CalculationError(
        f"No GOSI annuities rate bracket found for {calculation_date.isoformat()}."
    )


def calculate_gosi(
    basic_salary: NumericInput,
    housing_allowance: NumericInput = Decimal("0"),
    *,
    is_saudi: bool = True,
    is_legacy_system: bool = False,
    calculation_date: date | datetime | None = None,
    min_contributory_wage: NumericInput | None = None,
) -> GOSIResult:
    """Calculate monthly GOSI contributions for an employee and employer.

    Contributory wage equals ``basic_salary + housing_allowance`` capped at
    45,000 SAR. No minimum wage floor is enforced automatically because the
    minimum threshold under the new GOSI system is not confirmed; pass
    ``min_contributory_wage`` explicitly if you want a lower bound applied.

    Note:
        New-system Saudi annuities rates for periods after 2025-06-30 are
        derived from the official 0.5% annual increase rule per side and
        should be reviewed against GOSI announcements.

    Args:
        basic_salary: Monthly basic salary in SAR (must be >= 0).
        housing_allowance: Monthly housing allowance in SAR (must be >= 0).
        is_saudi: True for Saudi nationals, False for non-Saudis.
        is_legacy_system: True if the subscriber has a GOSI contribution prior
            to 2024-07-03 (legacy system); False for the new system.
        calculation_date: Date (or datetime) for determining phased new-system
            rates. Defaults to ``date.today()``.
        min_contributory_wage: Optional minimum contributory wage floor in SAR.

    Returns:
        GOSIResult with component breakdowns and totals rounded to 2 decimal places.

    Raises:
        CalculationError: If any input is negative, invalid, or out of range.
    """
    try:
        basic = to_decimal(basic_salary, "basic_salary")
        housing = to_decimal(housing_allowance, "housing_allowance")
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc

    if basic < 0:
        raise CalculationError("basic_salary must be >= 0.")
    if housing < 0:
        raise CalculationError("housing_allowance must be >= 0.")

    if not isinstance(is_saudi, bool):
        raise CalculationError("is_saudi must be a bool.")
    if not isinstance(is_legacy_system, bool):
        raise CalculationError("is_legacy_system must be a bool.")

    if calculation_date is None:
        calc_date = date.today()
    elif isinstance(calculation_date, datetime):
        calc_date = calculation_date.date()
    elif isinstance(calculation_date, date):
        calc_date = calculation_date
    else:
        raise CalculationError("calculation_date must be a datetime.date or datetime.datetime.")

    max_wage = GOSI_RATES.max_contributory_wage.value
    contributory_wage = min(basic + housing, max_wage)

    if min_contributory_wage is not None:
        try:
            min_wage = to_decimal(min_contributory_wage, "min_contributory_wage")
        except ValueError as exc:
            raise CalculationError(str(exc)) from exc
        if min_wage < 0:
            raise CalculationError("min_contributory_wage must be >= 0.")
        if min_wage > max_wage:
            raise CalculationError(
                f"min_contributory_wage cannot exceed the maximum cap of {max_wage} SAR."
            )
        if contributory_wage < min_wage:
            contributory_wage = min_wage

    contributory_wage = quantize_sar(contributory_wage)

    hazards_employer_rate = GOSI_RATES.occupational_hazards_employer_rate.value

    if is_saudi:
        if is_legacy_system:
            ann_emp_rate = GOSI_RATES.legacy_annuities_employee_rate.value
            ann_er_rate = GOSI_RATES.legacy_annuities_employer_rate.value
        else:
            ann_emp_rate, ann_er_rate = _get_new_system_annuities_rates(calc_date)
        saned_emp_rate = GOSI_RATES.saned_employee_rate.value
        saned_er_rate = GOSI_RATES.saned_employer_rate.value
    else:
        ann_emp_rate = Decimal("0")
        ann_er_rate = Decimal("0")
        saned_emp_rate = Decimal("0")
        saned_er_rate = Decimal("0")

    employee_annuities = quantize_sar(contributory_wage * ann_emp_rate)
    employer_annuities = quantize_sar(contributory_wage * ann_er_rate)
    employee_saned = quantize_sar(contributory_wage * saned_emp_rate)
    employer_saned = quantize_sar(contributory_wage * saned_er_rate)
    employer_hazards = quantize_sar(contributory_wage * hazards_employer_rate)

    employee_total = employee_annuities + employee_saned
    employer_total = employer_annuities + employer_saned + employer_hazards
    total = employee_total + employer_total

    return GOSIResult(
        contributory_wage=contributory_wage,
        employee_annuities=employee_annuities,
        employer_annuities=employer_annuities,
        employee_saned=employee_saned,
        employer_saned=employer_saned,
        employer_occupational_hazards=employer_hazards,
        employee_total=employee_total,
        employer_total=employer_total,
        total=total,
        employee_rate=ann_emp_rate + saned_emp_rate,
        employer_rate=ann_er_rate + saned_er_rate + hazards_employer_rate,
        calculation_date=calc_date,
    )
