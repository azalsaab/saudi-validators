"""Tests for payment fee calculator and published presets."""

from __future__ import annotations

from decimal import Decimal

import pytest

from saudi_validators.data.fees import FEE_PRESETS
from saudi_validators.exceptions import CalculationError
from saudi_validators.fees import calculate_payment_fee, calculate_preset_fee


def test_general_payment_fee_without_vat() -> None:
    res = calculate_payment_fee(1000, percentage_rate=Decimal("0.025"), fixed_fee=Decimal("1"))
    assert res.gross_amount == Decimal("1000.00")
    assert res.fee == Decimal("26.00")
    assert res.fee_vat == Decimal("0.00")
    assert res.total_fee == Decimal("26.00")
    assert res.net_amount == Decimal("974.00")


def test_general_payment_fee_with_cap_and_vat() -> None:
    res = calculate_payment_fee(
        amount=50_000,
        percentage_rate=Decimal("0.01"),
        fixed_fee=Decimal("0"),
        max_fee=Decimal("160"),
        vat_rate=Decimal("0.15"),
    )
    assert res.fee == Decimal("160.00")
    assert res.fee_vat == Decimal("24.00")
    assert res.total_fee == Decimal("184.00")
    assert res.net_amount == Decimal("49816.00")


def test_preset_mada_pos_alrajhi_tiers_and_cap() -> None:
    # <= 100 SAR: 0.7%
    res_100 = calculate_preset_fee(100, "mada_pos_alrajhi")
    assert res_100.fee == Decimal("0.70")
    assert res_100.net_amount == Decimal("99.30")

    # > 100 SAR: 0.8%
    res_101 = calculate_preset_fee(101, "mada_pos_alrajhi")
    assert res_101.fee == Decimal("0.81")  # 101 * 0.008 = 0.808 -> 0.81

    # Capped at 160 SAR (20,000 * 0.008 = 160; 30,000 * 0.008 = 240 -> 160)
    res_capped = calculate_preset_fee(30_000, "mada_pos_alrajhi")
    assert res_capped.fee == Decimal("160.00")
    assert res_capped.net_amount == Decimal("29840.00")


def test_preset_paylink_mada_and_card_start() -> None:
    mada = calculate_preset_fee(200, "paylink_mada_start")
    assert mada.fee == Decimal("3.00")  # 1% of 200 + 1
    assert mada.fee_vat == Decimal("0.00")
    assert mada.net_amount == Decimal("197.00")

    card = calculate_preset_fee(200, "paylink_card_start", vat_rate=Decimal("0.15"))
    assert card.fee == Decimal("6.50")  # 2.75% of 200 + 1
    assert card.fee_vat == Decimal("0.98")  # 6.50 * 0.15 = 0.975 -> 0.98
    assert card.total_fee == Decimal("7.48")
    assert card.net_amount == Decimal("192.52")


def test_bnpl_not_in_presets() -> None:
    assert set(FEE_PRESETS.keys()) == {
        "mada_pos_alrajhi",
        "paylink_mada_start",
        "paylink_card_start",
    }
    with pytest.raises(CalculationError, match="Unknown fee preset"):
        calculate_preset_fee(500, "tabby")
    with pytest.raises(CalculationError, match="Unknown fee preset"):
        calculate_preset_fee(500, "tamara")


def test_fee_invalid_inputs() -> None:
    with pytest.raises(CalculationError, match="amount"):
        calculate_payment_fee(-1, percentage_rate=Decimal("0.01"))
    with pytest.raises(CalculationError, match="percentage_rate"):
        calculate_payment_fee(100, percentage_rate=Decimal("-0.01"))
    with pytest.raises(CalculationError, match="fixed_fee"):
        calculate_payment_fee(100, percentage_rate=Decimal("0.01"), fixed_fee=-1)
    with pytest.raises(CalculationError, match="max_fee"):
        calculate_payment_fee(100, percentage_rate=Decimal("0.01"), max_fee=-5)
    with pytest.raises(CalculationError, match="vat_rate"):
        calculate_payment_fee(100, percentage_rate=Decimal("0.01"), vat_rate=Decimal("-0.15"))
