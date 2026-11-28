"""Caso de uso: criar um evento.

Responsabilidade unica (SRP): apenas monta um Event valido e pede para o
repositorio persisti-lo. Nao sabe nada sobre precificacao, pagamento ou
notificacao — essas sao responsabilidades de outros casos de uso.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import uuid4

from eventflow.domain.entities import Event
from eventflow.domain.ports import EventRepository
from eventflow.domain.value_objects import Money


@dataclass(frozen=True)
class CreateEventInput:
    name: str
    location: str
    starts_at: datetime
    capacity: int
    base_price: Money


class CreateEventUseCase:
    def __init__(self, event_repository: EventRepository) -> None:
        self._event_repository = event_repository

    def execute(self, data: CreateEventInput) -> Event:
        event = Event(
            id=str(uuid4()),
            name=data.name,
            location=data.location,
            starts_at=data.starts_at,
            capacity=data.capacity,
            base_price=data.base_price,
        )
        self._event_repository.save(event)
        return event
