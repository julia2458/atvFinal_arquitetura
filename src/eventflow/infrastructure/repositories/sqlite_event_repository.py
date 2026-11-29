"""Implementacao de EventRepository (domain/ports.py) usando SQLAlchemy/SQLite.

Esta e uma das duas implementacoes da mesma porta no projeto — a outra e
`InMemoryEventRepository` (ver in_memory_repository.py). Os casos de uso
funcionam identicamente com qualquer uma das duas, o que evidencia o
Liskov Substitution Principle (docs/4-solid.md, secao LSP).
"""

from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker

from eventflow.domain.entities import Event
from eventflow.domain.value_objects import Money
from eventflow.infrastructure.models import EventModel


def _to_model(event: Event) -> EventModel:
    return EventModel(
        id=event.id,
        name=event.name,
        location=event.location,
        starts_at=event.starts_at,
        capacity=event.capacity,
        tickets_sold=event.tickets_sold,
        base_price_cents=event.base_price.cents,
        base_price_currency=event.base_price.currency,
    )


def _to_entity(model: EventModel) -> Event:
    return Event(
        id=model.id,
        name=model.name,
        location=model.location,
        starts_at=model.starts_at,
        capacity=model.capacity,
        tickets_sold=model.tickets_sold,
        base_price=Money(cents=model.base_price_cents, currency=model.base_price_currency),
    )


class SqliteEventRepository:
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory

    def save(self, event: Event) -> None:
        session: Session = self._session_factory()
        try:
            session.merge(_to_model(event))
            session.commit()
        finally:
            session.close()

    def get_by_id(self, event_id: str) -> Event | None:
        session: Session = self._session_factory()
        try:
            model = session.get(EventModel, event_id)
            return _to_entity(model) if model else None
        finally:
            session.close()

    def list_all(self) -> list[Event]:
        session: Session = self._session_factory()
        try:
            models = session.query(EventModel).all()
            return [_to_entity(model) for model in models]
        finally:
            session.close()
