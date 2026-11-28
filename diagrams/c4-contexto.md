# Diagrama C4 — Contexto

Fonte Mermaid deste diagrama (também embutido em `docs/3-arquitetura.md`).

```mermaid
C4Context
    title Diagrama de Contexto — EventFlow

    Person(organizador, "Organizador", "Cria eventos e define capacidade/preco base")
    Person(participante, "Participante", "Compra ingressos e faz check-in no evento")

    System(eventflow, "EventFlow", "Plataforma de gestao de eventos e emissao de ingressos digitais")

    System_Ext(gateway, "Gateway de Pagamento", "Processa cobrancas (simulado neste trabalho)")
    System_Ext(notificacao, "Provedor de Notificacao", "Email/SMS (simulado neste trabalho)")

    Rel(organizador, eventflow, "Cria e consulta eventos", "chamada HTTP")
    Rel(participante, eventflow, "Compra ingresso, faz check-in", "chamada HTTP")
    Rel(eventflow, gateway, "Cobra o ingresso", "chamada HTTP")
    Rel(eventflow, notificacao, "Envia confirmacao de compra/check-in", "chamada HTTP")
```
