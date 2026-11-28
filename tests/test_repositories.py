"""Suite parametrizada rodada contra as duas implementacoes de cada porta.

Se qualquer implementacao concreta exigisse um comportamento especial do
chamador, estes testes quebrariam — o fato de rodarem identicos contra
SQLite e em memoria e a demonstracao pratica do Liskov Substitution
Principle (ver docs/4-solid.md, secao LSP).
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from eventflow.domain.entities import Attendee, Event, Ticket
from eventflow.domain.value_objects import Money, TicketCategory, TicketStatus
from eventflow.infrastructure.db import create_session_factory
from eventflow.infrastructure.repositories.in_memory_repository import (
    InMemoryEventRepository,
    InMemoryTicketRepository,
)
from eventflow.infrastructure.repositories.sqlite_event_repository import SqliteEventRepository
from eventflow.infrastructure.repositories.sqlite_ticket_repository import SqliteTicketRepository


def _sqlite_event_repository() -> SqliteEventRepository:
    session_factory = create_session_factory("sqlite:///:memory:")
    return SqliteEventRepository(session_factory)


def _sqlite_ticket_repository() -> SqliteTicketRepository:
    session_factory = create_session_factory("sqlite:///:memory:")
    return SqliteTicketRepository(session_factory)


@pytest.fixture(params=[InMemoryEventRepository, _sqlite_event_repository])
def event_repository(request):
    return request.param()


@pytest.fixture(params=[InMemoryTicketRepository, _sqlite_ticket_repository])
def ticket_repository(request):
    return request.param()


def make_event() -> Event:
    return Event(
        id="evt-1",
        name="PyCon Campinas",
        location="Campinas",
        starts_at=datetime.now(UTC),
        capacity=100,
        base_price=Money.from_reais(100),
    )


def make_ticket() -> Ticket:
    return Ticket(
        id="tkt-1",
        event_id="evt-1",
        attendee=Attendee(id="att-1", name="Ana", email="ana@example.com"),
        category=TicketCategory.STANDARD,
        price=Money.from_reais(100),
        status=TicketStatus.RESERVED,
    )


def test_event_repository_save_and_get_by_id(event_repository):
    event = make_event()

    event_repository.save(event)
    found = event_repository.get_by_id(event.id)

    assert found is not None
    assert found.id == event.id
    assert found.name == event.name
    assert found.base_price == event.base_price


def test_event_repository_get_by_id_returns_none_when_missing(event_repository):
    assert event_repository.get_by_id("nao-existe") is None


def test_event_repository_list_all(event_repository):
    event_repository.save(make_event())

    events = event_repository.list_all()

    assert len(events) == 1


def test_ticket_repository_save_and_get_by_id(ticket_repository):
    ticket = make_ticket()

    ticket_repository.save(ticket)
    found = ticket_repository.get_by_id(ticket.id)

    assert found is not None
    assert found.attendee.email == "ana@example.com"
    assert found.status == TicketStatus.RESERVED


def test_ticket_repository_list_by_event(ticket_repository):
    ticket_repository.save(make_ticket())

    tickets = ticket_repository.list_by_event("evt-1")

    assert len(tickets) == 1
    assert tickets[0].event_id == "evt-1"
