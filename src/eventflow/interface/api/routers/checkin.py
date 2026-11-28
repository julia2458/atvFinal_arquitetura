"""Rota HTTP para check-in de ingressos na entrada do evento."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from eventflow.application.use_cases.check_in import CheckInUseCase
from eventflow.interface.api.dependencies import get_check_in_use_case
from eventflow.interface.api.schemas import TicketResponse

router = APIRouter(tags=["check-in"])


@router.post("/tickets/{ticket_id}/check-in", response_model=TicketResponse)
def check_in(
    ticket_id: str,
    use_case: CheckInUseCase = Depends(get_check_in_use_case),
) -> TicketResponse:
    ticket = use_case.execute(ticket_id)
    return TicketResponse.from_entity(ticket)
