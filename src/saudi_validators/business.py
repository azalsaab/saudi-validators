"""Business profitability and break-even calculators using exact Decimal arithmetic."""

from __future__ import annotations

from decimal import Decimal

from saudi_validators._normalize import NumericInput, to_decimal
from saudi_validators.exceptions import CalculationError


def _parse_break_even_inputs(
    fixed_costs: NumericInput,
    price_per_unit: NumericInput,
    variable_cost_per_unit: NumericInput,
) -> tuple[Decimal, Decimal, Decimal]:
    try:
        fixed = to_decimal(fixed_costs, "fixed_costs")
        price = to_decimal(price_per_unit, "price_per_unit")
        variable = to_decimal(variable_cost_per_unit, "variable_cost_per_unit")
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc

    if fixed < 0:
        raise CalculationError("fixed_costs must be >= 0.")
    if variable < 0:
        raise CalculationError("variable_cost_per_unit must be >= 0.")

    contribution_margin = price - variable
    if contribution_margin <= 0:
        raise CalculationError(
            "price_per_unit must be strictly greater than variable_cost_per_unit."
        )

    return fixed, price, contribution_margin


def break_even_units(
    fixed_costs: NumericInput,
    price_per_unit: NumericInput,
    variable_cost_per_unit: NumericInput,
) -> Decimal:
    """Calculate the number of units needed to reach break-even.

    Args:
        fixed_costs: Total fixed costs (must be >= 0).
        price_per_unit: Selling price per unit (must be > variable_cost_per_unit).
        variable_cost_per_unit: Variable cost per unit (must be >= 0).

    Returns:
        Exact break-even unit count as a Decimal.

    Raises:
        CalculationError: If costs are negative or price_per_unit <= variable_cost_per_unit.
    """
    fixed, _, contribution_margin = _parse_break_even_inputs(
        fixed_costs, price_per_unit, variable_cost_per_unit
    )
    return fixed / contribution_margin


def break_even_revenue(
    fixed_costs: NumericInput,
    price_per_unit: NumericInput,
    variable_cost_per_unit: NumericInput,
) -> Decimal:
    """Calculate the revenue needed to reach break-even.

    Computed directly as ``(fixed_costs * price_per_unit) / contribution_margin``
    to avoid intermediate repeating-decimal rounding loss.

    Args:
        fixed_costs: Total fixed costs (must be >= 0).
        price_per_unit: Selling price per unit (must be > variable_cost_per_unit).
        variable_cost_per_unit: Variable cost per unit (must be >= 0).

    Returns:
        Break-even revenue as a Decimal.

    Raises:
        CalculationError: If costs are negative or price_per_unit <= variable_cost_per_unit.
    """
    fixed, price, contribution_margin = _parse_break_even_inputs(
        fixed_costs, price_per_unit, variable_cost_per_unit
    )
    return (fixed * price) / contribution_margin


def net_profit(revenue: NumericInput, *costs: NumericInput) -> Decimal:
    """Calculate net profit by subtracting one or more cost items from revenue.

    Args:
        revenue: Total revenue (must be >= 0).
        *costs: Zero or more non-negative cost amounts to deduct.

    Returns:
        Net profit (may be negative if total costs exceed revenue) as a Decimal.

    Raises:
        CalculationError: If revenue or any cost is negative or invalid.
    """
    try:
        rev = to_decimal(revenue, "revenue")
        cost_values = [to_decimal(c, f"costs[{idx}]") for idx, c in enumerate(costs)]
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc

    if rev < 0:
        raise CalculationError("revenue must be >= 0.")
    for idx, cost in enumerate(cost_values):
        if cost < 0:
            raise CalculationError(f"costs[{idx}] must be >= 0.")

    total_costs = sum(cost_values, Decimal("0"))
    return rev - total_costs


def profit_margin(revenue: NumericInput, *costs: NumericInput) -> Decimal:
    """Calculate net profit margin as a ratio (net_profit / revenue).

    For example, a 25% profit margin is returned as ``Decimal("0.25")``.

    Args:
        revenue: Total revenue (must be > 0).
        *costs: Zero or more non-negative cost amounts to deduct.

    Returns:
        Net profit margin ratio as a Decimal.

    Raises:
        CalculationError: If revenue <= 0 or any cost is negative or invalid.
    """
    try:
        rev = to_decimal(revenue, "revenue")
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc

    if rev <= 0:
        raise CalculationError("revenue must be strictly greater than 0 to compute profit margin.")

    profit = net_profit(rev, *costs)
    return profit / rev
