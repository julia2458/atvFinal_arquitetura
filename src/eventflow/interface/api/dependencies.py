"""Composicao da aplicacao (raiz de injecao de dependencias).

Este e o unico modulo que conhece TODAS as implementacoes concretas
(SQLite, gateway de pagamento resiliente, fabricas de notificador) e as
"pluga" nas portas que dominio/aplicacao esperam (Dependency Inversion
Principle — ver docs/4-solid.md, secao DIP). Trocar SQLite por outro banco,
ou o notificador de console por email, muda apenas este arquivo.

Os `get_*_use_case` declaram suas dependencias via `Depends(...)`, em vez
de chamar os outros providers diretamente como funcoes Python comuns — assim
o FastAPI resolve a arvore inteira, e testes podem sobrescrever qualquer
dependencia (`app.dependency_overrides`) em qualquer nivel, nao so nas
rotas (ver tests/test_api.py).
"""

from __future__ import annotations

from functools import lru_cache

from fastapi import Depends

from eventflow.application.notifications import EventPublisher
from eventflow.application.use_cases.check_in import CheckInUseCase
from eventflow.application.use_cases.create_event import CreateEventUseCase
from eventflow.application.use_cases.purchase_ticket import PurchaseTicketUseCase
from eventflow.domain.ports import EventRepository, PaymentGateway, TicketRepository
from eventflow.infrastructure.db import create_session_factory
from eventflow.infrastructure.notifiers.factories import ConsoleNotifierFactory
from eventflow.infrastructure.payment.mock_payment_gateway import MockPaymentGateway
from eventflow.infrastructure.payment.resilient_payment_gateway import ResilientPaymentGateway
from eventflow.infrastructure.repositories.sqlite_event_repository import SqliteEventRepository
from eventflow.infrastructure.repositories.sqlite_ticket_repository import SqliteTicketRepository


@lru_cache
def get_event_repository() -> EventRepository:
    return SqliteEventRepository(create_session_factory())


@lru_cache
def get_ticket_repository() -> TicketRepository:
    return SqliteTicketRepository(create_session_factory())


@lru_cache
def get_payment_gateway() -> PaymentGateway:
    return ResilientPaymentGateway(MockPaymentGateway())


@lru_cache
def get_event_publisher() -> EventPublisher:
    publisher = EventPublisher()
    # Canal de notificacao padrao do MVP: console/log. Trocar para email ou
    # SMS e so escolher outra NotifierFactory (ver infrastructure/notifiers/factories.py).
    publisher.subscribe(ConsoleNotifierFactory().build_subscriber())
    return publisher


def get_create_event_use_case(
    event_repository: EventRepository = Depends(get_event_repository),
) -> CreateEventUseCase:
    return CreateEventUseCase(event_repository)


def get_purchase_ticket_use_case(
    event_repository: EventRepository = Depends(get_event_repository),
    ticket_repository: TicketRepository = Depends(get_ticket_repository),
    payment_gateway: PaymentGateway = Depends(get_payment_gateway),
    event_publisher: EventPublisher = Depends(get_event_publisher),
) -> PurchaseTicketUseCase:
    return PurchaseTicketUseCase(
        event_repository, ticket_repository, payment_gateway, event_publisher
    )


def get_check_in_use_case(
    ticket_repository: TicketRepository = Depends(get_ticket_repository),
    event_publisher: EventPublisher = Depends(get_event_publisher),
) -> CheckInUseCase:
    return CheckInUseCase(ticket_repository, event_publisher)
