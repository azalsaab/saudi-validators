"""Published Saudi payment fee presets with source metadata.

Only publicly published fee schedules are included here. Providers without
publicly published standard pricing (such as Tabby and Tamara) are intentionally
excluded and must be calculated with merchant-specific contracted rates.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

VERIFIED_DATE = "2026-12-05"
ALRAJHI_POS_SOURCE = (
    "https://www.alrajhibank.com.sa/-/media/Project/AlrajhiPWS/Shared/Home/"
    "Business/Cash-Management/Reprice-Debit-and-Credit-for-POS-1.pdf"
)
PAYLINK_SOURCE = "https://register.paylink.sa/"


@dataclass(frozen=True)
class FeeTier:
    """A fee tier applying up to an optional inclusive maximum transaction amount."""

    max_amount: Decimal | None
    percentage_rate: Decimal
    fixed_fee: Decimal = Decimal("0")


@dataclass(frozen=True)
class FeePreset:
    """Published payment fee schedule for a specific provider and channel."""

    name: str
    description: str
    tiers: tuple[FeeTier, ...]
    max_fee: Decimal | None
    source: str
    verified_at: str


FEE_PRESETS: dict[str, FeePreset] = {
    "mada_pos_alrajhi": FeePreset(
        name="mada_pos_alrajhi",
        description=(
            "Al Rajhi Bank mada POS: 0.7% up to 100 SAR, "
            "0.8% above 100 SAR, capped at 160 SAR."
        ),
        tiers=(
            FeeTier(max_amount=Decimal("100"), percentage_rate=Decimal("0.007")),
            FeeTier(max_amount=None, percentage_rate=Decimal("0.008")),
        ),
        max_fee=Decimal("160"),
        source=ALRAJHI_POS_SOURCE,
        verified_at=VERIFIED_DATE,
    ),
    "paylink_mada_start": FeePreset(
        name="paylink_mada_start",
        description="Paylink Start plan (mada): 1% + 1 SAR per transaction.",
        tiers=(
            FeeTier(
                max_amount=None,
                percentage_rate=Decimal("0.01"),
                fixed_fee=Decimal("1"),
            ),
        ),
        max_fee=None,
        source=PAYLINK_SOURCE,
        verified_at=VERIFIED_DATE,
    ),
    "paylink_card_start": FeePreset(
        name="paylink_card_start",
        description="Paylink Start plan (Visa/Mastercard): 2.75% + 1 SAR per transaction.",
        tiers=(
            FeeTier(
                max_amount=None,
                percentage_rate=Decimal("0.0275"),
                fixed_fee=Decimal("1"),
            ),
        ),
        max_fee=None,
        source=PAYLINK_SOURCE,
        verified_at=VERIFIED_DATE,
    ),
}
