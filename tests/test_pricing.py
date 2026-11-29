from datetime import UTC, datetime, timedelta

import pytest

from eventflow.application.pricing import (
    EarlyBirdPricingStrategy,
    EarlyBirdWindowClosedError,
    StandardPricingStrategy,
    VipPricingStrategy,
    resolve_pricing_strategy,
)
from eventflow.domain.entities import Event
from eventflow.domain.value_objects import Money, TicketCategory


def make_event(days_until_start: int) -> Event:
    return Event(
        id="evt-1",
        name="PyCon Campinas",
        location="Campinas",
        starts_at=datetime.now(UTC) + timedelta(days=days_until_start),
        capacity=100,
        base_price=Money.from_reais(100),
    )


def test_standard_pricing_returns_base_price():
    event = make_event(days_until_start=5)

    price = StandardPricingStrategy().calculate_price(event, datetime.now(UTC))

    assert price == Money.from_reais(100)


def test_early_bird_applies_discount_within_window():
    event = make_event(days_until_start=40)

    price = EarlyBirdPricingStrategy().calculate_price(event, datetime.now(UTC))

    assert price == Money.from_reais(80)


def test_early_bird_rejects_purchase_outside_window():
    event = make_event(days_until_start=5)

    with pytest.raises(EarlyBirdWindowClosedError):
        EarlyBirdPricingStrategy().calculate_price(event, datetime.now(UTC))


def test_vip_applies_surcharge():
    event = make_event(days_until_start=5)

    price = VipPricingStrategy().calculate_price(event, datetime.now(UTC))

    assert price == Money.from_reais(150)


@pytest.mark.parametrize(
    ("category", "expected_type"),
    [
        (TicketCategory.STANDARD, StandardPricingStrategy),
        (TicketCategory.EARLY_BIRD, EarlyBirdPricingStrategy),
        (TicketCategory.VIP, VipPricingStrategy),
    ],
)
def test_resolve_pricing_strategy_returns_expected_strategy(category, expected_type):
    strategy = resolve_pricing_strategy(category)

    assert isinstance(strategy, expected_type)
