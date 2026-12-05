"""Tests for business break-even and profitability calculators."""

from __future__ import annotations

from decimal import Decimal

import pytest

from saudi_validators.business import (
    break_even_revenue,
    break_even_units,
    net_profit,
    profit_margin,
)
from saudi_validators.exceptions import CalculationError


def test_break_even_units_and_revenue() -> None:
    assert break_even_units(50_000, 100, 60) == Decimal("1250")
    assert break_even_revenue(50_000, 100, 60) == Decimal("125000")
    assert break_even_units(0, 50, 20) == Decimal("0")
    assert break_even_revenue(0, 50, 20) == Decimal("0")


def test_break_even_revenue_exact_with_repeating_unit_division() -> None:
    # 100 / 3 repeats in Decimal, but (100 * 3) / 3 must remain exact Decimal("100")
    assert break_even_revenue(100, 3, 0) == Decimal("100")


def test_break_even_invalid_price_le_variable_cost() -> None:
    with pytest.raises(CalculationError, match="strictly greater"):
        break_even_units(10_000, 50, 50)
    with pytest.raises(CalculationError, match="strictly greater"):
        break_even_units(10_000, 40, 50)
    with pytest.raises(CalculationError, match="strictly greater"):
        break_even_revenue(10_000, 40, 50)


def test_break_even_negative_costs_rejected() -> None:
    with pytest.raises(CalculationError, match="fixed_costs"):
        break_even_units(-1, 100, 50)
    with pytest.raises(CalculationError, match="variable_cost_per_unit"):
        break_even_units(1000, 100, -1)


def test_net_profit_and_profit_margin() -> None:
    assert net_profit(100_000, 40_000, 25_000) == Decimal("35000")
    assert net_profit(50_000, 60_000) == Decimal("-10000")
    assert net_profit(10_000) == Decimal("10000")

    assert profit_margin(100_000, 40_000, 25_000) == Decimal("0.35")
    assert profit_margin(50_000, 60_000) == Decimal("-0.2")


def test_net_profit_and_margin_invalid_inputs() -> None:
    with pytest.raises(CalculationError, match="revenue"):
        net_profit(-100, 10)
    with pytest.raises(CalculationError, match=r"costs\[0\]"):
        net_profit(100, -10)
    with pytest.raises(CalculationError, match="strictly greater than 0"):
        profit_margin(0, 10)
    with pytest.raises(CalculationError, match="strictly greater than 0"):
        profit_margin(-100, 10)
