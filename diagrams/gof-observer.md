# Diagrama de classes — Observer (notificação de eventos de domínio)

```mermaid
classDiagram
    class DomainEventSubscriber {
        <<interface>>
        +handle(event) None
    }
    class NotifyingSubscriber {
        -notifier: Notifier
        -formatter: MessageFormatter
        +handle(event) None
    }
    class EventPublisher {
        -subscribers: list~DomainEventSubscriber~
        +subscribe(subscriber) None
        +publish(event) None
    }
    class DomainEvent
    class TicketPurchased
    class AttendeeCheckedIn

    DomainEventSubscriber <|.. NotifyingSubscriber
    EventPublisher o-- DomainEventSubscriber : notifica
    DomainEvent <|-- TicketPurchased
    DomainEvent <|-- AttendeeCheckedIn
    EventPublisher ..> DomainEvent : publish(event)
```
