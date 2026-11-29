# Diagrama C4 — Contêineres

Fonte Mermaid deste diagrama (também embutido em `docs/3-arquitetura.md`).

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
