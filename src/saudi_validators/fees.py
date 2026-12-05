"""Saudi payment processing fee calculator and published provider presets.

Note on BNPL providers (Tabby, Tamara):
    Tabby and Tamara do not publish standard public fee schedules. No default
    rates are provided for them; merchants must pass their contracted
    ``percentage_rate`` and ``fixed_fee`` directly to ``calculate_payment_fee``.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from saudi_validators._normalize import NumericInput, quantize_sar, to_decimal
from saudi_validators.data.fees import FEE_PRESETS
from saudi_validators.exceptions import CalculationError


@dataclass(frozen=True)
class PaymentFeeResult:
    """Breakdown of a payment processing fee calculation in SAR."""

    gross_amount: Decimal
    fee: Decimal
    fee_vat: Decimal
    total_fee: Decimal
    net_amount: Decimal


def calculate_payment_fee(
    amount: NumericInput,
    *,
    percentage_rate: NumericInput,
    fixed_fee: NumericInput = Decimal("0"),
    max_fee: NumericInput | None = None,
    vat_rate: NumericInput | None = None,
) -> PaymentFeeResult:
    """Calculate processing fee, optional VAT on the fee, and merchant net amount.

    Args:
        amount: Gross transaction amount in SAR (must be >= 0).
        percentage_rate: Percentage fee as a decimal fraction (e.g., ``Decimal("0.01")``
            for 1%, ``Decimal("0.0275")`` for 2.75%). Must be >= 0.
        fixed_fee: Fixed per-transaction fee in SAR (default ``0``, must be >= 0).
        max_fee: Optional maximum cap applied to the pre-VAT fee in SAR (must be >= 0).
        vat_rate: Optional VAT rate applied to the fee as a decimal fraction
            (e.g., ``Decimal("0.15")`` for 15%). Disabled by default (``None``).

    Returns:
        PaymentFeeResult rounded to 2 decimal places (halalas).

    Raises:
        CalculationError: If any numeric input is invalid or negative.
    """
    try:
        gross = to_decimal(amount, "amount")
        pct = to_decimal(percentage_rate, "percentage_rate")
        fixed = to_decimal(fixed_fee, "fixed_fee")
        cap = to_decimal(max_fee, "max_fee") if max_fee is not None else None
        vat = to_decimal(vat_rate, "vat_rate") if vat_rate is not None else None
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc

    if gross < 0:
        raise CalculationError("amount must be >= 0.")
    if pct < 0:
        raise CalculationError("percentage_rate must be >= 0.")
    if fixed < 0:
        raise CalculationError("fixed_fee must be >= 0.")
    if cap is not None and cap < 0:
        raise CalculationError("max_fee must be >= 0.")
    if vat is not None and vat < 0:
        raise CalculationError("vat_rate must be >= 0.")

    raw_fee = (gross * pct) + fixed
    if cap is not None and raw_fee > cap:
        raw_fee = cap

    fee = quantize_sar(raw_fee)
    fee_vat = quantize_sar(fee * vat) if vat is not None else Decimal("0.00")
    total_fee = fee + fee_vat
    gross_q = quantize_sar(gross)
    net_amount = gross_q - total_fee

    return PaymentFeeResult(
        gross_amount=gross_q,
        fee=fee,
        fee_vat=fee_vat,
        total_fee=total_fee,
        net_amount=net_amount,
    )


def calculate_preset_fee(
    amount: NumericInput,
    preset: str,
    *,
    vat_rate: NumericInput | None = None,
) -> PaymentFeeResult:
    """Calculate payment fees using a published provider preset.

    Available presets (all backed by publicly published schedules):
        - ``"mada_pos_alrajhi"``
        - ``"paylink_mada_start"``
        - ``"paylink_card_start"``

    Args:
        amount: Gross transaction amount in SAR (must be >= 0).
        preset: Key from ``saudi_validators.data.FEE_PRESETS``.
        vat_rate: Optional VAT rate applied to the fee (disabled by default).

    Returns:
        PaymentFeeResult rounded to 2 decimal places.

    Raises:
        CalculationError: If the preset name is unknown or inputs are invalid.
    """
    if preset not in FEE_PRESETS:
        available = ", ".join(sorted(FEE_PRESETS))
        raise CalculationError(f"Unknown fee preset {preset!r}. Available presets: {available}.")

    try:
        gross = to_decimal(amount, "amount")
    except ValueError as exc:
        raise CalculationError(str(exc)) from exc

    if gross < 0:
        raise CalculationError("amount must be >= 0.")

    preset_spec = FEE_PRESETS[preset]
    selected_tier = None
    for tier in preset_spec.tiers:
        if tier.max_amount is None or gross <= tier.max_amount:
            selected_tier = tier
            break

    if selected_tier is None:
        raise CalculationError(f"No fee tier matched amount {gross} for preset {preset!r}.")

    return calculate_payment_fee(
        gross,
        percentage_rate=selected_tier.percentage_rate,
        fixed_fee=selected_tier.fixed_fee,
        max_fee=preset_spec.max_fee,
        vat_rate=vat_rate,
    )
