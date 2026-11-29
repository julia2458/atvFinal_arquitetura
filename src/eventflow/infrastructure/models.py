"""Modelos ORM (SQLAlchemy) — representacao de persistencia, separada das
entidades de dominio (eventflow.domain.entities).

Manter os modelos ORM separados das entidades de dominio evita que
decisoes de banco (nomes de coluna, tipos de dado) vazem para as regras de
negocio — as funcoes `*_to_model` / `model_to_*` nos repositorios fazem a
conversao nos dois sentidos.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from eventflow.infrastructure.db import Base


class EventModel(Base):
    __tablename__ = "events"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    location: Mapped[str] = mapped_column(String, nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    tickets_sold: Mapped[int] = mapped_column(Integer, default=0)
    base_price_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    base_price_currency: Mapped[str] = mapped_column(String, default="BRL")

    tickets: Mapped[list[TicketModel]] = relationship(back_populates="event")


class TicketModel(Base):
    __tablename__ = "tickets"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    event_id: Mapped[str] = mapped_column(ForeignKey("events.id"), nullable=False)
    attendee_id: Mapped[str] = mapped_column(String, nullable=False)
    attendee_name: Mapped[str] = mapped_column(String, nullable=False)
    attendee_email: Mapped[str] = mapped_column(String, nullable=False)
    category: Mapped[str] = mapped_column(String, nullable=False)
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    price_currency: Mapped[str] = mapped_column(String, default="BRL")
    status: Mapped[str] = mapped_column(String, nullable=False)

    event: Mapped[EventModel] = relationship(back_populates="tickets")
