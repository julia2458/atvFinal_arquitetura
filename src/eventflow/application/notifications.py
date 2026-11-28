"""Notificacoes de eventos de dominio — padroes Factory Method e Observer (GoF).

Problema real: quando um ingresso e comprado ou um attendee faz check-in, o
sistema precisa avisar pessoas interessadas (o proprio comprador, o
organizador do evento) por canais diferentes (email, SMS, console), sem que
o codigo que dispara o aviso (os casos de uso) conheca como cada canal
funciona nem quantos assinantes existem.

- **Observer**: `EventPublisher` e o "subject"; qualquer objeto que implemente
  `DomainEventSubscriber` (domain/ports.py) pode se inscrever com
  `subscribe()` e passa a ser notificado a cada `publish()`, sem acoplamento
  entre quem publica e quem assina (ver docs/6-gof.md, secao Observer).
- **Factory Method**: `NotifierFactory` e a "creator" abstrata; subclasses
  concretas (em infrastructure/notifiers/factories.py) decidem qual
  implementacao de `Notifier` sera instanciada. O metodo-template
  `build_subscriber()` usa o metodo de fabrica `create_notifier()` sem saber
  qual canal sera usado (ver docs/6-gof.md, secao Factory Method).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable

from eventflow.domain.events import AttendeeCheckedIn, DomainEvent, TicketPurchased
from eventflow.domain.ports import DomainEventSubscriber, Notifier

MessageFormatter = Callable[[DomainEvent], tuple[str, str] | None]


def default_message_formatter(event: DomainEvent) -> tuple[str, str] | None:
    """Formata (destinatario, mensagem) a partir de um DomainEvent conhecido.

    Retorna None para eventos que este formatter nao sabe tratar — o
    assinante simplesmente ignora o evento nesse caso.
    """
    if isinstance(event, TicketPurchased):
        return event.attendee_email, f"Ingresso {event.ticket_id} confirmado. Ate breve!"
    if isinstance(event, AttendeeCheckedIn):
        return (
            event.attendee_name,
            f"Check-in realizado para o ingresso {event.ticket_id}. Aproveite o evento!",
        )
    return None


class NotifyingSubscriber:
    """Observer concreto: reage a um DomainEvent enviando uma notificacao."""

    def __init__(self, notifier: Notifier, formatter: MessageFormatter = default_message_formatter):
        self._notifier = notifier
        self._formatter = formatter

    def handle(self, event: DomainEvent) -> None:
        formatted = self._formatter(event)
        if formatted is None:
            return
        recipient, message = formatted
        self._notifier.send(recipient, message)


class EventPublisher:
    """Subject do padrao Observer: mantem a lista de assinantes e notifica a todos."""

    def __init__(self) -> None:
        self._subscribers: list[DomainEventSubscriber] = []

    def subscribe(self, subscriber: DomainEventSubscriber) -> None:
        self._subscribers.append(subscriber)

    def publish(self, event: DomainEvent) -> None:
        for subscriber in self._subscribers:
            subscriber.handle(event)


class NotifierFactory(ABC):
    """Creator abstrata do padrao Factory Method.

    `build_subscriber` e o metodo-template: ele sempre monta um
    `NotifyingSubscriber`, mas delega a criacao do `Notifier` concreto para
    `create_notifier()`, que cada subclasse concreta implementa (ver
    infrastructure/notifiers/factories.py). Assim, adicionar um canal novo
    (ex: push notification) nao exige alterar `EventPublisher` nem os casos
    de uso que publicam eventos.
    """

    @abstractmethod
    def create_notifier(self) -> Notifier: ...

    def build_subscriber(
        self, formatter: MessageFormatter = default_message_formatter
    ) -> DomainEventSubscriber:
        return NotifyingSubscriber(self.create_notifier(), formatter)
