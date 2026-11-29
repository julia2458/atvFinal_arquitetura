"""Caso de uso: check-in de um ingresso na entrada do evento.

Responsabilidade unica: validar que o ingresso pode entrar (delegando a
regra de transicao de estado para a propria entidade `Ticket`), persistir e
notificar. Reutiliza a mesma infraestrutura de notificacao (Observer) do
fluxo de compra, sem duplicar logica de envio de mensagem.
"""

from __future__ import annotations

from eventflow.application.errors import TicketNotFoundError
from eventflow.application.notifications import EventPublisher
from eventflow.domain.entities import Ticket
from eventflow.domain.events import AttendeeCheckedIn
from eventflow.domain.ports import TicketRepository


class CheckInUseCase:
    def __init__(
        self,
        ticket_repository: TicketRepository,
        event_publisher: EventPublisher,
    ) -> None:
        self._ticket_repository = ticket_repository
        self._event_publisher = event_publisher

    def execute(self, ticket_id: str) -> Ticket:
        ticket = self._ticket_repository.get_by_id(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(f"Ingresso {ticket_id} nao encontrado")

        ticket.check_in()  # levanta InvalidTicketStateError se nao estiver pago
        self._ticket_repository.save(ticket)

        self._event_publisher.publish(
            AttendeeCheckedIn(
                ticket_id=ticket.id,
                event_id=ticket.event_id,
                attendee_name=ticket.attendee.name,
            )
        )
        return ticket
