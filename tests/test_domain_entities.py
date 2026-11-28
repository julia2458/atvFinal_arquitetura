from datetime import UTC, datetime, timedelta

import pytest

from eventflow.domain.entities import (
    Attendee,
    Event,
    EventSoldOutError,
    InvalidTicketStateError,
    Ticket,
)
from eventflow.domain.value_objects import Money, TicketCategory, TicketStatus


def make_event(capacity: int = 1, days_until_start: int = 40) -> Event:
    return Event(
        id="evt-1",
        name="PyCon Campinas",
        location="Campinas",
        starts_at=datetime.now(UTC) + timedelta(days=days_until_start),
        capacity=capacity,
        base_price=Money.from_reais(100),
    )


def make_attendee() -> Attendee:
    return Attendee(id="att-1", name="Ana", email="ana@example.com")


def test_event_register_sale_respects_capacity():
    event = make_event(capacity=1)

    event.register_sale()

    assert event.tickets_sold == 1
    assert not event.has_capacity()
    with pytest.raises(EventSoldOutError):
        event.register_sale()


def test_event_early_bird_window():
    event = make_event(days_until_start=40)
    reference = datetime.now(UTC)

    assert event.is_early_bird_window(reference, days_before=30) is True
    assert event.is_early_bird_window(reference, days_before=35) is True
    assert event.is_early_bird_window(reference, days_before=41) is False


def test_ticket_lifecycle_happy_path():
    ticket = Ticket(
        id="tkt-1",
        event_id="evt-1",
        attendee=make_attendee(),
        category=TicketCategory.STANDARD,
        price=Money.from_reais(100),
    )

    assert ticket.status == TicketStatus.RESERVED
    ticket.mark_paid()
    assert ticket.status == TicketStatus.PAID
    ticket.check_in()
    assert ticket.status == TicketStatus.CHECKED_IN


def test_ticket_cannot_check_in_without_payment():
    ticket = Ticket(
        id="tkt-2",
        event_id="evt-1",
        attendee=make_attendee(),
        category=TicketCategory.STANDARD,
        price=Money.from_reais(100),
    )

    with pytest.raises(InvalidTicketStateError):
        ticket.check_in()


def test_money_arithmetic_and_percentage():
    price = Money.from_reais(100)

    discounted = price - price.percentage(20)

    assert discounted == Money.from_reais(80)
    with pytest.raises(ValueError):
        Money(cents=-1)
