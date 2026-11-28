"""DTOs da API (Pydantic) — fronteira entre o mundo HTTP e o dominio.

Nenhuma entidade de dominio e exposta diretamente pela API: os schemas
convertem explicitamente nos dois sentidos, para que uma mudanca no
contrato HTTP nao force uma mudanca na regra de negocio, e vice-versa.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from eventflow.domain.entities import Event, Ticket
from eventflow.domain.value_objects import Money, TicketCategory

TicketCategoryLiteral = Literal["standard", "early_bird", "vip"]

_CATEGORY_BY_LITERAL = {
    "standard": TicketCategory.STANDARD,
    "early_bird": TicketCategory.EARLY_BIRD,
    "vip": TicketCategory.VIP,
}


def category_from_literal(value: TicketCategoryLiteral) -> TicketCategory:
    return _CATEGORY_BY_LITERAL[value]


class CreateEventRequest(BaseModel):
    name: str
    location: str
    starts_at: datetime
    capacity: int = Field(gt=0)
    base_price_reais: float = Field(gt=0)


class EventResponse(BaseModel):
    id: str
    name: str
    location: str
    starts_at: datetime
    capacity: int
    tickets_sold: int
    base_price_reais: float

    @classmethod
    def from_entity(cls, event: Event) -> EventResponse:
        return cls(
            id=event.id,
            name=event.name,
            location=event.location,
            starts_at=event.starts_at,
            capacity=event.capacity,
            tickets_sold=event.tickets_sold,
            base_price_reais=event.base_price.cents / 100,
        )


class PurchaseTicketRequest(BaseModel):
    attendee_name: str
    attendee_email: EmailStr
    category: TicketCategoryLiteral


class TicketResponse(BaseModel):
    id: str
    event_id: str
    attendee_name: str
    attendee_email: str
    category: str
    price_reais: float
    status: str

    @classmethod
    def from_entity(cls, ticket: Ticket) -> TicketResponse:
        return cls(
            id=ticket.id,
            event_id=ticket.event_id,
            attendee_name=ticket.attendee.name,
            attendee_email=ticket.attendee.email,
            category=ticket.category.name.lower(),
            price_reais=ticket.price.cents / 100,
            status=ticket.status.name.lower(),
        )


def money_from_reais(reais: float) -> Money:
    return Money.from_reais(reais)


class ErrorResponse(BaseModel):
    detail: str
