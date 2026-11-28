"""Caso de uso: comprar um ingresso — o fluxo central do EventFlow.

Este caso de uso e o ponto onde todos os conceitos pedidos na atividade se
encontram (ver docs/3-arquitetura.md, diagrama de sequencia):

- **DIP**: depende apenas das portas `EventRepository`, `TicketRepository`
  e `PaymentGateway` (domain/ports.py) — nunca de SQLite, do mock de
  pagamento ou de qualquer classe concreta.
- **Strategy**: delega o calculo do preco para `resolve_pricing_strategy`.
- **Observer**: publica `TicketPurchased` no `EventPublisher` ao final,
  sem saber quem (nem quantos) vai reagir a isso.
- **SRP**: a unica responsabilidade desta classe e orquestrar o fluxo de
  compra; cada passo (precificar, cobrar, persistir, notificar) e
  delegado a um colaborador especializado.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from eventflow.application.errors import EventNotFoundError, PaymentFailedError
from eventflow.application.notifications import EventPublisher
from eventflow.application.pricing import resolve_pricing_strategy
from eventflow.domain.entities import Attendee, EventSoldOutError, Ticket
from eventflow.domain.events import TicketPurchased
from eventflow.domain.ports import EventRepository, PaymentGateway, TicketRepository
from eventflow.domain.value_objects import TicketCategory


@dataclass(frozen=True)
class PurchaseTicketInput:
    event_id: str
    attendee: Attendee
    category: TicketCategory


class PurchaseTicketUseCase:
    def __init__(
        self,
        event_repository: EventRepository,
        ticket_repository: TicketRepository,
        payment_gateway: PaymentGateway,
        event_publisher: EventPublisher,
    ) -> None:
        self._event_repository = event_repository
        self._ticket_repository = ticket_repository
        self._payment_gateway = payment_gateway
        self._event_publisher = event_publisher

    def execute(self, data: PurchaseTicketInput) -> Ticket:
        event = self._event_repository.get_by_id(data.event_id)
        if event is None:
            raise EventNotFoundError(f"Evento {data.event_id} nao encontrado")
        if not event.has_capacity():
            raise EventSoldOutError(f"Evento '{event.name}' esgotado")

        strategy = resolve_pricing_strategy(data.category)
        price = strategy.calculate_price(event, datetime.now(UTC))

        ticket = Ticket(
            id=str(uuid4()),
            event_id=event.id,
            attendee=data.attendee,
            category=data.category,
            price=price,
        )

        # Tratamento de erro explicito: qualquer falha do gateway (exception de uma
        # implementacao crua, ou um PaymentResult.success=False apos retries do
        # ResilientPaymentGateway) vira um PaymentFailedError da aplicacao — quem
        # chama este caso de uso nunca precisa conhecer detalhes de infraestrutura.
        try:
            payment_result = self._payment_gateway.charge(price, reference=ticket.id)
        except Exception as exc:
            raise PaymentFailedError(
                f"Pagamento recusado para o ingresso {ticket.id}: {exc}"
            ) from exc

        if not payment_result.success:
            raise PaymentFailedError(
                f"Pagamento recusado para o ingresso {ticket.id}: {payment_result.message}"
            )

        ticket.mark_paid()
        event.register_sale()
        self._ticket_repository.save(ticket)
        self._event_repository.save(event)

        self._event_publisher.publish(
            TicketPurchased(
                ticket_id=ticket.id,
                event_id=event.id,
                attendee_email=data.attendee.email,
                attendee_name=data.attendee.name,
            )
        )
        return ticket
