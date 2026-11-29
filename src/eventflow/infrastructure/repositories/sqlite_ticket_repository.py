"""Implementacao de TicketRepository (domain/ports.py) usando SQLAlchemy/SQLite."""

from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker

from eventflow.domain.entities import Attendee, Ticket
from eventflow.domain.value_objects import Money, TicketCategory, TicketStatus
from eventflow.infrastructure.models import TicketModel


def _to_model(ticket: Ticket) -> TicketModel:
    return TicketModel(
        id=ticket.id,
        event_id=ticket.event_id,
        attendee_id=ticket.attendee.id,
        attendee_name=ticket.attendee.name,
        attendee_email=ticket.attendee.email,
        category=ticket.category.name,
        price_cents=ticket.price.cents,
        price_currency=ticket.price.currency,
        status=ticket.status.name,
    )


def _to_entity(model: TicketModel) -> Ticket:
    return Ticket(
        id=model.id,
        event_id=model.event_id,
        attendee=Attendee(
            id=model.attendee_id, name=model.attendee_name, email=model.attendee_email
        ),
        category=TicketCategory[model.category],
        price=Money(cents=model.price_cents, currency=model.price_currency),
        status=TicketStatus[model.status],
    )


class SqliteTicketRepository:
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory

    def save(self, ticket: Ticket) -> None:
        session: Session = self._session_factory()
        try:
            session.merge(_to_model(ticket))
            session.commit()
        finally:
            session.close()

    def get_by_id(self, ticket_id: str) -> Ticket | None:
        session: Session = self._session_factory()
        try:
            model = session.get(TicketModel, ticket_id)
            return _to_entity(model) if model else None
        finally:
            session.close()

    def list_by_event(self, event_id: str) -> list[Ticket]:
        session: Session = self._session_factory()
        try:
            models = session.query(TicketModel).filter_by(event_id=event_id).all()
            return [_to_entity(model) for model in models]
        finally:
            session.close()
