# 3. Arquitetura

## 3.1 Plano macro

O EventFlow é um **monólito modular** (não distribuído): um único processo
implantável, organizado internamente em módulos com fronteiras de
responsabilidade claras. Ver [ADR-0001](../adrs/0001-estilo-arquitetural-monolito-modular.md)
para a justificativa completa usando "quando adotar", "quando evitar" e
"custo real".

### Estilos descartados

1. **Microsserviços.** Descartado porque o domínio é pequeno e a equipe é
   única — o "custo real" de microsserviços (rede entre serviços,
   consistência eventual, múltiplos pipelines) não se paga aqui. Detalhe
   em ADR-0001.
2. **Monólito em camadas tradicional, sem portas/interfaces.** Descartado
   porque acopla regra de negócio a infraestrutura e inviabiliza
   demonstrar DIP/LSP no código, que é exigência central da disciplina.
   Detalhe em [ADR-0003](../adrs/0003-organizacao-interna-hexagonal.md).

## 3.2 Plano interno

Internamente, o monólito segue uma organização em **portas e adaptadores**
(estilo hexagonal), com a regra de dependência de uma única via: quem está
mais "dentro" (domínio) nunca conhece quem está mais "fora"
(infraestrutura/interface).

### Mapeamento pasta → camada

| Pasta | Camada | Responsabilidade |
|---|---|---|
| `src/eventflow/domain/` | Domínio | Entidades (`entities.py`), value objects (`value_objects.py`), eventos de domínio (`events.py`) e portas/interfaces (`ports.py`) |
| `src/eventflow/application/` | Aplicação | Casos de uso (`use_cases/`), precificação (`pricing.py`), notificação (`notifications.py`) — orquestram o domínio, dependem só de portas |
| `src/eventflow/infrastructure/` | Infraestrutura | Implementações concretas das portas: repositórios SQLite/memória, notificadores, gateway de pagamento resiliente |
| `src/eventflow/interface/api/` | Interface | Rotas FastAPI, schemas Pydantic e a raiz de composição (`dependencies.py`) que liga portas a implementações |

## 3.3 Diagramas C4

### Contexto

```mermaid
C4Context
    title Diagrama de Contexto — EventFlow

    Person(organizador, "Organizador", "Cria eventos e define capacidade/preco base")
    Person(participante, "Participante", "Compra ingressos e faz check-in no evento")

    System(eventflow, "EventFlow", "Plataforma de gestao de eventos e emissao de ingressos digitais")

    System_Ext(gateway, "Gateway de Pagamento", "Processa cobrancas (simulado neste trabalho)")
    System_Ext(notificacao, "Provedor de Notificacao", "Email/SMS (simulado neste trabalho)")

    Rel(organizador, eventflow, "chamada", "HTTPS/JSON - cria e consulta eventos")
    Rel(participante, eventflow, "chamada", "HTTPS/JSON - compra ingresso, faz check-in")
    Rel(eventflow, gateway, "chamada", "HTTP - cobra o ingresso")
    Rel(eventflow, notificacao, "evento", "confirmacao de compra/check-in via Observer")
```

### Contêineres

```mermaid
C4Container
    title Diagrama de Conteineres — EventFlow

    Person(organizador, "Organizador")
    Person(participante, "Participante")

    System_Boundary(eventflow, "EventFlow") {
        Container(api, "API REST", "FastAPI / Python 3.12", "Expoe rotas de eventos, ingressos e check-in")
        ContainerDb(db, "Banco de Dados", "SQLite", "Armazena eventos e ingressos")
    }

    System_Ext(gateway, "Gateway de Pagamento", "Simulado")
    System_Ext(notificacao, "Provedor de Notificacao", "Simulado")

    Rel(organizador, api, "chamada", "HTTPS/JSON")
    Rel(participante, api, "chamada", "HTTPS/JSON")
    Rel(api, db, "chamada", "SQL via SQLAlchemy")
    Rel(api, gateway, "chamada", "HTTP - cobra o ingresso")
    Rel(api, notificacao, "evento", "notificacao via Observer")
```

### Componentes

```mermaid
C4Component
    title Diagrama de Componentes — API EventFlow

    Container_Boundary(api, "API REST (interface/ + application/)") {
        Component(routers, "Routers", "FastAPI APIRouter", "Traduz HTTP em chamadas aos casos de uso (interface/api/routers)")
        Component(usecases, "Casos de uso", "Python", "PurchaseTicketUseCase, CheckInUseCase, CreateEventUseCase (application/use_cases)")
        Component(pricing, "Pricing Strategy", "Python", "Calculo de preco por categoria (application/pricing.py)")
        Component(notifications, "Observer / Factory Method", "Python", "EventPublisher, NotifierFactory (application/notifications.py)")
        Component(domain, "Dominio", "Python", "Entidades, value objects, portas (domain/)")
    }

    Container_Boundary(infra, "Infraestrutura (infrastructure/)") {
        Component(repo, "Repositorios SQLite", "SQLAlchemy", "Implementa EventRepository/TicketRepository")
        Component(payment, "Gateway de pagamento resiliente", "Python", "Retry + circuit breaker sobre o mock")
        Component(notifiers, "Notificadores concretos", "Python", "Email/SMS/Console")
    }

    ContainerDb(db, "Banco SQLite")
    System_Ext(gateway, "Gateway de pagamento externo (simulado)")

    Rel(routers, usecases, "chamada")
    Rel(usecases, domain, "chamada", "usa entidades/portas")
    Rel(usecases, pricing, "chamada", "resolve estrategia")
    Rel(usecases, notifications, "evento", "publica TicketPurchased/AttendeeCheckedIn")
    Rel(usecases, repo, "chamada", "via porta EventRepository/TicketRepository")
    Rel(usecases, payment, "chamada", "via porta PaymentGateway")
    Rel(notifications, notifiers, "chamada", "via porta Notifier")
    Rel(repo, db, "chamada", "SQL")
    Rel(payment, gateway, "chamada", "HTTP simulado")
```

## 3.4 Diagrama de sequência — compra de ingresso

Fluxo central do sistema: `POST /events/{event_id}/tickets`
(`src/eventflow/interface/api/routers/tickets.py`,
`src/eventflow/application/use_cases/purchase_ticket.py`).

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
