"""Testes de integracao da API, ponta a ponta pelas rotas HTTP.

As dependencias de infraestrutura sao substituidas por implementacoes em
memoria via `app.dependency_overrides` do FastAPI — assim os testes nao
tocam um banco SQLite real nem dependem de estado entre execucoes.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from eventflow.application.notifications import EventPublisher
from eventflow.infrastructure.notifiers.factories import ConsoleNotifierFactory
from eventflow.infrastructure.payment.mock_payment_gateway import MockPaymentGateway
from eventflow.infrastructure.repositories.in_memory_repository import (
    InMemoryEventRepository,
    InMemoryTicketRepository,
)
from eventflow.interface.api import dependencies
from eventflow.interface.api.main import app


@pytest.fixture
def client():
    event_repository = InMemoryEventRepository()
    ticket_repository = InMemoryTicketRepository()
    payment_gateway = MockPaymentGateway()
    event_publisher = EventPublisher()
    event_publisher.subscribe(ConsoleNotifierFactory().build_subscriber())

    app.dependency_overrides[dependencies.get_event_repository] = lambda: event_repository
    app.dependency_overrides[dependencies.get_ticket_repository] = lambda: ticket_repository
    app.dependency_overrides[dependencies.get_payment_gateway] = lambda: payment_gateway
    app.dependency_overrides[dependencies.get_event_publisher] = lambda: event_publisher

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def _create_event(client: TestClient) -> dict:
    response = client.post(
        "/events",
        json={
            "name": "PyCon Campinas",
            "location": "Campinas",
            "starts_at": "2030-01-01T10:00:00Z",
            "capacity": 1,
            "base_price_reais": 100.0,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_health_check_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_full_purchase_and_checkin_flow(client):
    event = _create_event(client)

    purchase_response = client.post(
        f"/events/{event['id']}/tickets",
        json={
            "attendee_name": "Ana",
            "attendee_email": "ana@example.com",
            "category": "standard",
        },
    )
    assert purchase_response.status_code == 201
    ticket = purchase_response.json()
    assert ticket["status"] == "paid"
    assert ticket["price_reais"] == 100.0

    check_in_response = client.post(f"/tickets/{ticket['id']}/check-in")
    assert check_in_response.status_code == 200
    assert check_in_response.json()["status"] == "checked_in"


def test_purchase_fails_with_409_when_event_is_sold_out(client):
    event = _create_event(client)
    client.post(
        f"/events/{event['id']}/tickets",
        json={"attendee_name": "Ana", "attendee_email": "ana@example.com", "category": "standard"},
    )

    response = client.post(
        f"/events/{event['id']}/tickets",
        json={
            "attendee_name": "Bruno",
            "attendee_email": "bruno@example.com",
            "category": "standard",
        },
    )

    assert response.status_code == 409


def test_get_event_returns_404_when_missing(client):
    response = client.get("/events/nao-existe")

    assert response.status_code == 404


def test_list_events_returns_created_events(client):
    _create_event(client)

    response = client.get("/events")

    assert response.status_code == 200
    assert len(response.json()) == 1
