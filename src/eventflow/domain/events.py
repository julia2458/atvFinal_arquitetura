"""Eventos de dominio usados pelo padrao Observer (ver application/notifications.py).

Um DomainEvent descreve algo que ja aconteceu no sistema. O EventPublisher
(o "subject" do Observer) notifica todos os assinantes registrados sempre
que um destes eventos ocorre, sem que o codigo que dispara o evento saiba
quais assinantes existem (baixo acoplamento — ver docs/6-gof.md, secao Observer).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime


def _utcnow() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class DomainEvent:
    occurred_at: datetime = field(default_factory=_utcnow)


@dataclass(frozen=True)
class TicketPurchased(DomainEvent):
    ticket_id: str = ""
    event_id: str = ""
    attendee_email: str = ""
    attendee_name: str = ""


@dataclass(frozen=True)
class AttendeeCheckedIn(DomainEvent):
    ticket_id: str = ""
    event_id: str = ""
    attendee_name: str = ""
