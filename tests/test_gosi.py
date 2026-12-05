"""Tests for GOSI contribution calculator."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from saudi_validators.exceptions import CalculationError
from saudi_validators.gosi import calculate_gosi


def test_gosi_saudi_legacy_system() -> None:
    res = calculate_gosi(
        basic_salary=8000,
        housing_allowance=2000,
        is_saudi=True,
        is_legacy_system=True,
        calculation_date=date(2026, 12, 5),
    )
    assert res.contributory_wage == Decimal("10000.00")
    assert res.employee_annuities == Decimal("900.00")
    assert res.employer_annuities == Decimal("900.00")
    assert res.employee_saned == Decimal("75.00")
    assert res.employer_saned == Decimal("75.00")
    assert res.employer_occupational_hazards == Decimal("200.00")
    assert res.employee_total == Decimal("975.00")
    assert res.employer_total == Decimal("1175.00")
    assert res.total == Decimal("2150.00")
    assert res.employee_rate == Decimal("0.0975")
    assert res.employer_rate == Decimal("0.1175")


@pytest.mark.parametrize(
    ("calc_date", "expected_annuities_rate", "expected_emp_total", "expected_er_total"),
    [
        (date(2024, 7, 3), Decimal("0.09"), Decimal("975.00"), Decimal("1175.00")),
        (date(2025, 6, 30), Decimal("0.09"), Decimal("975.00"), Decimal("1175.00")),
        (date(2025, 7, 1), Decimal("0.095"), Decimal("1025.00"), Decimal("1225.00")),
        (date(2026, 6, 30), Decimal("0.095"), Decimal("1025.00"), Decimal("1225.00")),
        (date(2026, 7, 1), Decimal("0.10"), Decimal("1075.00"), Decimal("1275.00")),
        (date(2027, 6, 30), Decimal("0.10"), Decimal("1075.00"), Decimal("1275.00")),
        (date(2027, 7, 1), Decimal("0.105"), Decimal("1125.00"), Decimal("1325.00")),
        (date(2028, 6, 30), Decimal("0.105"), Decimal("1125.00"), Decimal("1325.00")),
        (date(2028, 7, 1), Decimal("0.11"), Decimal("1175.00"), Decimal("1375.00")),
        (date(2030, 1, 15), Decimal("0.11"), Decimal("1175.00"), Decimal("1375.00")),
    ],
)
def test_gosi_saudi_new_system_schedule_boundaries(
    calc_date: date,
    expected_annuities_rate: Decimal,
    expected_emp_total: Decimal,
    expected_er_total: Decimal,
) -> None:
    res = calculate_gosi(
        basic_salary=10000,
        housing_allowance=0,
        is_saudi=True,
        is_legacy_system=False,
        calculation_date=calc_date,
    )
    assert res.employee_rate == expected_annuities_rate + Decimal("0.0075")
    assert res.employer_rate == expected_annuities_rate + Decimal("0.0075") + Decimal("0.02")
    assert res.employee_total == expected_emp_total
    assert res.employer_total == expected_er_total
    assert res.total == expected_emp_total + expected_er_total


def test_gosi_accepts_datetime_calculation_date() -> None:
    res = calculate_gosi(
        basic_salary=10000,
        is_saudi=True,
        is_legacy_system=False,
        calculation_date=datetime(2026, 12, 5, 9, 30, 0),
    )
    assert res.calculation_date == date(2026, 12, 5)
    assert res.employee_total == Decimal("1075.00")


def test_gosi_non_saudi() -> None:
    res = calculate_gosi(
        basic_salary=10000,
        housing_allowance=2500,
        is_saudi=False,
        is_legacy_system=False,
        calculation_date=date(2026, 12, 5),
    )
    assert res.contributory_wage == Decimal("12500.00")
    assert res.employee_annuities == Decimal("0.00")
    assert res.employee_saned == Decimal("0.00")
    assert res.employee_total == Decimal("0.00")
    assert res.employer_annuities == Decimal("0.00")
    assert res.employer_saned == Decimal("0.00")
    assert res.employer_occupational_hazards == Decimal("250.00")
    assert res.employer_total == Decimal("250.00")
    assert res.total == Decimal("250.00")


def test_gosi_wage_cap_45000() -> None:
    res = calculate_gosi(
        basic_salary=40000,
        housing_allowance=15000,
        is_saudi=False,
        calculation_date=date(2026, 12, 5),
    )
    assert res.contributory_wage == Decimal("45000.00")
    assert res.employer_occupational_hazards == Decimal("900.00")


def test_gosi_no_automatic_minimum_wage_and_optional_floor() -> None:
    # No minimum floor enforced automatically
    res_no_floor = calculate_gosi(
        basic_salary=1000,
        housing_allowance=0,
        is_saudi=False,
        calculation_date=date(2026, 12, 5),
    )
    assert res_no_floor.contributory_wage == Decimal("1000.00")
    assert res_no_floor.employer_total == Decimal("20.00")

    # Explicit optional minimum floor
    res_with_floor = calculate_gosi(
        basic_salary=1000,
        housing_allowance=0,
        is_saudi=False,
        calculation_date=date(2026, 12, 5),
        min_contributory_wage=1500,
    )
    assert res_with_floor.contributory_wage == Decimal("1500.00")
    assert res_with_floor.employer_total == Decimal("30.00")


def test_gosi_rounding_to_halalas() -> None:
    res = calculate_gosi(
        basic_salary="3333.33",
        housing_allowance="0",
        is_saudi=True,
        is_legacy_system=True,
        calculation_date=date(2026, 12, 5),
    )
    assert res.employee_annuities == Decimal("300.00")
    assert res.employee_saned == Decimal("25.00")
    assert res.employer_occupational_hazards == Decimal("66.67")
    assert res.total == res.employee_total + res.employer_total


def test_gosi_invalid_inputs() -> None:
    with pytest.raises(CalculationError, match="basic_salary"):
        calculate_gosi(-100)

    with pytest.raises(CalculationError, match="housing_allowance"):
        calculate_gosi(5000, -1)

    with pytest.raises(CalculationError, match="2024-07-03"):
        calculate_gosi(
            5000, is_saudi=True, is_legacy_system=False, calculation_date=date(2024, 7, 2)
        )

    with pytest.raises(CalculationError, match="min_contributory_wage"):
        calculate_gosi(5000, min_contributory_wage=-10)

    with pytest.raises(CalculationError, match="maximum cap"):
        calculate_gosi(5000, min_contributory_wage=50000)
