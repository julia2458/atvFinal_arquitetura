"""Portas (interfaces) do dominio — ponto central do Dependency Inversion Principle.

As camadas de dominio e aplicacao dependem apenas destas abstracoes, nunca de
implementacoes concretas (SQLite, SMTP, um gateway de pagamento real etc.).
As implementacoes ficam em `infrastructure/` e sao "plugadas" na composicao
da aplicacao (ver interface/api/main.py). Ver docs/4-solid.md, secao DIP.

As interfaces tambem sao mantidas pequenas e focadas (Interface Segregation
Principle): em vez de um unico `Repository` genérico com dezenas de metodos,
cada porta expõe somente o que seus clientes realmente usam.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from eventflow.domain.entities import Event, Ticket
from eventflow.domain.events import DomainEvent
from eventflow.domain.value_objects import Money


class EventRepository(Protocol):
    """Porta de persistencia para Event. Qualquer implementacao (SQLite, em
    memoria, etc.) e substituivel sem quebrar quem depende desta interface
    (Liskov Substitution Principle — ver docs/4-solid.md, secao LSP)."""

    def save(self, event: Event) -> None: ...

    def get_by_id(self, event_id: str) -> Event | None: ...

    def list_all(self) -> list[Event]: ...


class TicketRepository(Protocol):
    """Porta de persistencia para Ticket — segregada de EventRepository (ISP):
    um caso de uso que so lida com ingressos nao precisa conhecer metodos de
    evento, e vice-versa."""

    def save(self, ticket: Ticket) -> None: ...

    def get_by_id(self, ticket_id: str) -> Ticket | None: ...

    def list_by_event(self, event_id: str) -> list[Ticket]: ...


class Notifier(Protocol):
    """Porta minima de envio de notificacao — um unico metodo, um unico motivo
    para mudar (ISP + SRP). Implementacoes concretas: EmailNotifier,
    SmsNotifier, ConsoleNotifier (ver infrastructure/notifiers/)."""

    def send(self, recipient: str, message: str) -> None: ...


class DomainEventSubscriber(Protocol):
    """Papel de 'Observer' no padrao Observer: qualquer objeto que saiba reagir
    a um DomainEvent pode se inscrever no EventPublisher."""

    def handle(self, event: DomainEvent) -> None: ...


@dataclass(frozen=True)
class PaymentResult:
    success: bool
    reference: str
    message: str = ""


class PaymentGateway(Protocol):
    """Porta para cobranca. A implementacao de producao (mock, neste trabalho)
    e envolvida por um decorator de resiliencia — ver
    infrastructure/payment/resilient_payment_gateway.py e docs/7-transversal.md."""

    def charge(self, amount: Money, reference: str) -> PaymentResult: ...
