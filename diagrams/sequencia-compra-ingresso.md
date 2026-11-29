# Diagrama de sequência — Compra de ingresso

Fluxo central do sistema: `POST /events/{event_id}/tickets`. Fonte Mermaid
também embutida em `docs/3-arquitetura.md`.

```mermaid
sequenceDiagram
    actor Participante
    participant API as Router (tickets.py)
    participant UC as PurchaseTicketUseCase
    participant Pricing as PricingStrategy
    participant Gateway as ResilientPaymentGateway
    participant Repo as Event/TicketRepository
    participant Publisher as EventPublisher
    participant Notifier as NotifyingSubscriber

    Participante->>API: POST /events/{id}/tickets
    API->>UC: execute(PurchaseTicketInput)
    UC->>Repo: get_by_id(event_id)
    Repo-->>UC: Event
    UC->>Pricing: calculate_price(event, agora)
    Pricing-->>UC: Money (preco final)
    UC->>Gateway: charge(preco, ticket_id)

    alt pagamento aprovado
        Gateway-->>UC: PaymentResult(success=true)
        UC->>Repo: save(ticket pago), save(event atualizado)
        UC->>Publisher: publish(TicketPurchased)
        Publisher->>Notifier: handle(evento)
        Notifier-->>Participante: notificacao (email/console)
        UC-->>API: Ticket
        API-->>Participante: 201 Created
    else pagamento recusado
        Gateway-->>UC: falha (apos retries/circuit breaker)
        UC-->>API: PaymentFailedError
        API-->>Participante: 402 Payment Required
    end
```
