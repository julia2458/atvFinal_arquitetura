"""Rotas HTTP para compra e consulta de ingressos."""

from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, Depends

from eventflow.application.errors import TicketNotFoundError
from eventflow.application.use_cases.purchase_ticket import (
    PurchaseTicketInput,
    PurchaseTicketUseCase,
)
from eventflow.domain.entities import Attendee
from eventflow.domain.ports import TicketRepository
from eventflow.interface.api.dependencies import (
    get_purchase_ticket_use_case,
    get_ticket_repository,
)
from eventflow.interface.api.schemas import (
    PurchaseTicketRequest,
    TicketResponse,
    category_from_literal,
)

router = APIRouter(tags=["tickets"])


@router.post("/events/{event_id}/tickets", response_model=TicketResponse, status_code=201)
def purchase_ticket(
    event_id: str,
    request: PurchaseTicketRequest,
    use_case: PurchaseTicketUseCase = Depends(get_purchase_ticket_use_case),
) -> TicketResponse:
    ticket = use_case.execute(
        PurchaseTicketInput(
            event_id=event_id,
            attendee=Attendee(
                id=str(uuid4()), name=request.attendee_name, email=request.attendee_email
            ),
            category=category_from_literal(request.category),
        )
    )
    return TicketResponse.from_entity(ticket)


@router.get("/tickets/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: str,
    ticket_repository: TicketRepository = Depends(get_ticket_repository),
) -> TicketResponse:
    ticket = ticket_repository.get_by_id(ticket_id)
    if ticket is None:
        raise TicketNotFoundError(f"Ingresso {ticket_id} nao encontrado")
    return TicketResponse.from_entity(ticket)
