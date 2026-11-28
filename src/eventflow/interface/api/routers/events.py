"""Rotas HTTP para eventos."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from eventflow.application.errors import EventNotFoundError
from eventflow.application.use_cases.create_event import CreateEventInput, CreateEventUseCase
from eventflow.domain.ports import EventRepository
from eventflow.interface.api.dependencies import get_create_event_use_case, get_event_repository
from eventflow.interface.api.schemas import CreateEventRequest, EventResponse, money_from_reais

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventResponse, status_code=201)
def create_event(
    request: CreateEventRequest,
    use_case: CreateEventUseCase = Depends(get_create_event_use_case),
) -> EventResponse:
    event = use_case.execute(
        CreateEventInput(
            name=request.name,
            location=request.location,
            starts_at=request.starts_at,
            capacity=request.capacity,
            base_price=money_from_reais(request.base_price_reais),
        )
    )
    return EventResponse.from_entity(event)


@router.get("", response_model=list[EventResponse])
def list_events(
    event_repository: EventRepository = Depends(get_event_repository),
) -> list[EventResponse]:
    return [EventResponse.from_entity(event) for event in event_repository.list_all()]


@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: str,
    event_repository: EventRepository = Depends(get_event_repository),
) -> EventResponse:
    event = event_repository.get_by_id(event_id)
    if event is None:
        raise EventNotFoundError(f"Evento {event_id} nao encontrado")
    return EventResponse.from_entity(event)
