"""Entidades do dominio: Event, Attendee e Ticket.

Cada entidade tem identidade propria (id) e encapsula suas proprias regras
de negocio — nenhuma regra de "pode vender?" ou "pode entrar no evento?"
deve vazar para as camadas de aplicacao ou infraestrutura (alta coesao,
baixo acoplamento — ver docs/5-clean-code.md).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from eventflow.domain.value_objects import Money, TicketCategory, TicketStatus


class EventSoldOutError(Exception):
    """Levantada quando nao ha mais capacidade disponivel para o evento."""


class InvalidTicketStateError(Exception):
    """Levantada quando uma transicao de estado do ingresso nao e permitida."""


@dataclass
class Attendee:
    id: str
    name: str
    email: str


@dataclass
class Event:
    id: str
    name: str
    location: str
    starts_at: datetime
    capacity: int
    base_price: Money
    tickets_sold: int = 0

    def has_capacity(self) -> bool:
        return self.tickets_sold < self.capacity

    def register_sale(self) -> None:
        """Responsabilidade unica: manter a contagem de ingressos vendidos consistente (SRP)."""
        if not self.has_capacity():
            raise EventSoldOutError(f"Evento '{self.name}' esgotado")
        self.tickets_sold += 1

    def is_early_bird_window(self, reference: datetime, days_before: int = 30) -> bool:
        """Regra de negocio: ingresso early bird vale ate N dias antes do evento."""
        return (self.starts_at - reference).days >= days_before


@dataclass
class Ticket:
    id: str
    event_id: str
    attendee: Attendee
    category: TicketCategory
    price: Money
    status: TicketStatus = field(default=TicketStatus.RESERVED)

    def mark_paid(self) -> None:
        if self.status != TicketStatus.RESERVED:
            raise InvalidTicketStateError(
                f"Ingresso {self.id} nao pode ser pago a partir do estado {self.status}"
            )
        self.status = TicketStatus.PAID

    def check_in(self) -> None:
        if self.status != TicketStatus.PAID:
            raise InvalidTicketStateError(
                f"Ingresso {self.id} precisa estar pago para check-in (estado atual: {self.status})"
            )
        self.status = TicketStatus.CHECKED_IN

    def cancel(self) -> None:
        if self.status == TicketStatus.CHECKED_IN:
            raise InvalidTicketStateError("Ingresso ja usado (check-in) nao pode ser cancelado")
        self.status = TicketStatus.CANCELLED
