# Diagrama de classes — Factory Method (notificadores)

```mermaid
classDiagram
    class Notifier {
        <<interface>>
        +send(recipient, message) None
    }
    class ConsoleNotifier {
        +send(recipient, message) None
    }
    class EmailNotifier {
        +send(recipient, message) None
    }
    class SmsNotifier {
        +send(recipient, message) None
    }

    class NotifierFactory {
        <<abstract>>
        +create_notifier() Notifier
        +build_subscriber(formatter) DomainEventSubscriber
    }
    class EmailNotifierFactory {
        +create_notifier() Notifier
    }
    class SmsNotifierFactory {
        +create_notifier() Notifier
    }
    class ConsoleNotifierFactory {
        +create_notifier() Notifier
    }

    Notifier <|.. ConsoleNotifier
    Notifier <|.. EmailNotifier
    Notifier <|.. SmsNotifier

    NotifierFactory <|-- EmailNotifierFactory
    NotifierFactory <|-- SmsNotifierFactory
    NotifierFactory <|-- ConsoleNotifierFactory

    EmailNotifierFactory ..> EmailNotifier : cria
    SmsNotifierFactory ..> SmsNotifier : cria
    ConsoleNotifierFactory ..> ConsoleNotifier : cria
    NotifierFactory ..> Notifier : retorna (metodo de fabrica)
```
