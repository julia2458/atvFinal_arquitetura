# Diagrama C4 — Componentes (dentro do contêiner API REST)

Fonte Mermaid deste diagrama (também embutido em `docs/3-arquitetura.md`).
Cada componente corresponde a uma pasta/módulo real em `src/eventflow/`
(ver tabela de mapeamento em `docs/3-arquitetura.md`).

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
