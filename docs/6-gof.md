# 6. Padrões GoF

Nomes conforme o catálogo do [Refactoring Guru](https://refactoring.guru/pt-br/design-patterns/).

## Strategy (Comportamental)

**Problema concreto:** cada categoria de ingresso (padrão, early bird,
VIP) calcula o preço final de um jeito diferente, e novas categorias
continuariam aparecendo ao longo do trabalho. Um `if/elif` dentro do caso
de uso de compra exigiria editar `PurchaseTicketUseCase` a cada categoria
nova, violando o Open/Closed Principle (ver docs/4-solid.md).

**Onde está:**

```python
class PricingStrategy(Protocol):
    def calculate_price(self, event: Event, reference: datetime) -> Money: ...


class EarlyBirdPricingStrategy:
    def calculate_price(self, event: Event, reference: datetime) -> Money:
        if not event.is_early_bird_window(reference, days_before=self._days_before):
            raise EarlyBirdWindowClosedError(
                f"Janela de early bird encerrada para o evento '{event.name}'"
            )
        return event.base_price - event.base_price.percentage(self._discount_percent)
```

[`src/eventflow/application/pricing.py#L28-L53`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/application/pricing.py#L28-L53)

**Diagrama de classes:** `diagrams/gof-strategy.md`

```mermaid
classDiagram
    class PricingStrategy {
        <<interface>>
        +calculate_price(event, reference) Money
    }
    class StandardPricingStrategy
    class EarlyBirdPricingStrategy
    class VipPricingStrategy
    class PurchaseTicketUseCase

    PricingStrategy <|.. StandardPricingStrategy
    PricingStrategy <|.. EarlyBirdPricingStrategy
    PricingStrategy <|.. VipPricingStrategy
    PurchaseTicketUseCase ..> PricingStrategy : usa (resolve_pricing_strategy)
```

**Benefício e custo:** o caso de uso de compra nunca muda quando uma
categoria de preço muda ou é adicionada — o custo é mais uma classe por
categoria e um nível extra de indireção (quem lê `PurchaseTicketUseCase`
precisa ir até `resolve_pricing_strategy` para saber qual estratégia roda
em cada caso).

## Factory Method (Criação)

**Problema concreto:** o sistema precisa notificar por canais diferentes
(email, SMS, console) sempre que um ingresso é comprado ou há check-in,
sem que quem publica o evento (os casos de uso) precise saber como
construir cada tipo de notificador.

**Onde está:**

```python
class NotifierFactory(ABC):
    @abstractmethod
    def create_notifier(self) -> Notifier: ...

    def build_subscriber(
        self, formatter: MessageFormatter = default_message_formatter
    ) -> DomainEventSubscriber:
        return NotifyingSubscriber(self.create_notifier(), formatter)
```

[`src/eventflow/application/notifications.py#L76-L95`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/application/notifications.py#L76-L95)

```python
class EmailNotifierFactory(NotifierFactory):
    def create_notifier(self) -> Notifier:
        return EmailNotifier()
```

[`src/eventflow/infrastructure/notifiers/factories.py#L17-L19`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/infrastructure/notifiers/factories.py#L17-L19)

**Diagrama de classes:** `diagrams/gof-factory-method.md`

```mermaid
classDiagram
    class Notifier {
        <<interface>>
        +send(recipient, message) None
    }
    class NotifierFactory {
        <<abstract>>
        +create_notifier() Notifier
        +build_subscriber(formatter) DomainEventSubscriber
    }
    class EmailNotifierFactory
    class SmsNotifierFactory
    class ConsoleNotifierFactory

    NotifierFactory <|-- EmailNotifierFactory
    NotifierFactory <|-- SmsNotifierFactory
    NotifierFactory <|-- ConsoleNotifierFactory
    NotifierFactory ..> Notifier : retorna
```

**Benefício e custo:** adicionar um canal novo (ex: push notification) é
só criar `PushNotifierFactory` — nada em `EventPublisher` ou nos casos de
uso muda. O custo é a quantidade de classes pequenas (uma fábrica por
canal) para um comportamento que, sem o padrão, seria uma única função
`if/elif`.

## Observer (Comportamental)

**Problema concreto:** quando um ingresso é comprado ou há check-in,
várias partes do sistema podem querer reagir (notificar o participante,
no futuro talvez atualizar um painel do organizador), sem acoplar o caso
de uso de compra a cada um desses interessados.

**Onde está:**

```python
class EventPublisher:
    def __init__(self) -> None:
        self._subscribers: list[DomainEventSubscriber] = []

    def subscribe(self, subscriber: DomainEventSubscriber) -> None:
        self._subscribers.append(subscriber)

    def publish(self, event: DomainEvent) -> None:
        for subscriber in self._subscribers:
            subscriber.handle(event)
```

[`src/eventflow/application/notifications.py#L62-L73`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/application/notifications.py#L62-L73)

**Diagrama de classes:** `diagrams/gof-observer.md`

```mermaid
classDiagram
    class DomainEventSubscriber {
        <<interface>>
        +handle(event) None
    }
    class NotifyingSubscriber
    class EventPublisher {
        +subscribe(subscriber) None
        +publish(event) None
    }
    class DomainEvent
    class TicketPurchased
    class AttendeeCheckedIn

    DomainEventSubscriber <|.. NotifyingSubscriber
    EventPublisher o-- DomainEventSubscriber
    DomainEvent <|-- TicketPurchased
    DomainEvent <|-- AttendeeCheckedIn
```

**Benefício e custo:** `PurchaseTicketUseCase` e `CheckInUseCase` só
chamam `publish(...)` — quantos e quais assinantes existem é decidido na
raiz de composição (`interface/api/dependencies.py`), não no caso de uso.
O custo é que seguir "o que acontece depois da compra" exige ir até a
lista de assinantes registrados, em vez de ler uma chamada direta.
