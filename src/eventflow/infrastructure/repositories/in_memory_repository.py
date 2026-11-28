"""Implementacoes em memoria de EventRepository e TicketRepository.

Usadas nos testes de unidade dos casos de uso (rapidas, sem banco) e como
prova pratica de LSP: os casos de uso funcionam sem alteracao com esta
implementacao ou com a SQLite (ver sqlite_event_repository.py e
sqlite_ticket_repository.py).
"""

from __future__ import annotations

from eventflow.domain.entities import Event, Ticket


class InMemoryEventRepository:
    def __init__(self) -> None:
        self._events: dict[str, Event] = {}

    def save(self, event: Event) -> None:
        self._events[event.id] = event

    def get_by_id(self, event_id: str) -> Event | None:
        return self._events.get(event_id)

    def list_all(self) -> list[Event]:
        return list(self._events.values())


class InMemoryTicketRepository:
    def __init__(self) -> None:
        self._tickets: dict[str, Ticket] = {}

    def save(self, ticket: Ticket) -> None:
        self._tickets[ticket.id] = ticket

    def get_by_id(self, ticket_id: str) -> Ticket | None:
        return self._tickets.get(ticket_id)

    def list_by_event(self, event_id: str) -> list[Ticket]:
        return [t for t in self._tickets.values() if t.event_id == event_id]
