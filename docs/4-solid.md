# 4. SOLID

> Os links abaixo usam o formato de link permanente do GitHub
> (`blob/<hash-do-commit>/caminho#Lx-Ly`). O hash usado é o do commit mais
> recente do `main` no momento da entrega — ver nota no topo do README.md
> sobre como os links foram gerados.

## S — Single Responsibility Principle

`Event.register_sale()` tem uma única razão para mudar: a regra de "tem
vaga disponível?". Ela não sabe nada sobre preço, pagamento ou
notificação — essas responsabilidades vivem em outras classes
(`PricingStrategy`, `PaymentGateway`, `EventPublisher`).

```python
def register_sale(self) -> None:
    """Responsabilidade unica: manter a contagem de ingressos vendidos consistente (SRP)."""
    if not self.has_capacity():
        raise EventSoldOutError(f"Evento '{self.name}' esgotado")
    self.tickets_sold += 1
```

[`src/eventflow/domain/entities.py#L45-L49`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/domain/entities.py#L45-L49)

**Efeito no código:** `PurchaseTicketUseCase` (que orquestra a compra) não
precisa saber *como* a capacidade é controlada — só chama
`event.register_sale()` depois de confirmar o pagamento. Se a regra de
capacidade mudar (ex: permitir uma lista de espera), muda só aqui.

## O — Open/Closed Principle

`resolve_pricing_strategy` resolve qual `PricingStrategy` usar por
categoria, através de um dicionário de registro — não de uma cadeia de
`if/elif`.

```python
_STRATEGIES: dict[TicketCategory, PricingStrategy] = {
    TicketCategory.STANDARD: StandardPricingStrategy(),
    TicketCategory.EARLY_BIRD: EarlyBirdPricingStrategy(),
    TicketCategory.VIP: VipPricingStrategy(),
}


def resolve_pricing_strategy(category: TicketCategory) -> PricingStrategy:
    try:
        return _STRATEGIES[category]
    except KeyError as exc:
        raise ValueError(f"Nenhuma estrategia de preco registrada para {category}") from exc
```

[`src/eventflow/application/pricing.py#L66-L82`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/application/pricing.py#L66-L82)

**Efeito no código:** para adicionar uma categoria nova (ex: "estudante"),
o grupo cria uma classe nova implementando `PricingStrategy` e adiciona
uma linha neste dicionário — `PurchaseTicketUseCase` e o restante do
sistema não mudam uma linha (fechado para modificação, aberto para
extensão).

## L — Liskov Substitution Principle

`EventRepository` é uma interface (`Protocol`); `SqliteEventRepository` e
`InMemoryEventRepository` são duas implementações completamente
diferentes por dentro, mas intercambiáveis para quem as usa.

```python
class EventRepository(Protocol):
    def save(self, event: Event) -> None: ...
    def get_by_id(self, event_id: str) -> Event | None: ...
    def list_all(self) -> list[Event]: ...
```

[`src/eventflow/domain/ports.py#L23-L32`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/domain/ports.py#L23-L32)

**Efeito no código (prova em teste):** `tests/test_repositories.py` roda a
*mesma* suíte de testes injetando ora `InMemoryEventRepository`, ora
`SqliteEventRepository` (fixture parametrizada) — nenhum teste precisa
saber qual implementação recebeu, porque nenhuma das duas quebra o
contrato esperado pela outra.

## I — Interface Segregation Principle

Em vez de uma interface genérica de "repositório" com dezenas de métodos,
`domain/ports.py` separa cada porta pelo que seus clientes realmente usam:
`Notifier` tem um único método.

```python
class Notifier(Protocol):
    """Porta minima de envio de notificacao — um unico metodo, um unico motivo
    para mudar (ISP + SRP)."""

    def send(self, recipient: str, message: str) -> None: ...
```

[`src/eventflow/domain/ports.py#L47-L52`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/domain/ports.py#L47-L52)

**Efeito no código:** `EventRepository` e `TicketRepository` também são
separadas uma da outra (linhas 23-44 do mesmo arquivo) — um caso de uso
que só lida com ingressos (como `CheckInUseCase`) depende apenas de
`TicketRepository`, nunca precisa receber (nem implementar um stub de)
métodos de `EventRepository` que não usaria.

## D — Dependency Inversion Principle

`PurchaseTicketUseCase` recebe suas dependências como portas abstratas no
construtor — nunca importa SQLAlchemy, FastAPI ou o mock de pagamento.

```python
class PurchaseTicketUseCase:
    def __init__(
        self,
        event_repository: EventRepository,
        ticket_repository: TicketRepository,
        payment_gateway: PaymentGateway,
        event_publisher: EventPublisher,
    ) -> None:
```

[`src/eventflow/application/use_cases/purchase_ticket.py#L39-L46`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/application/use_cases/purchase_ticket.py#L39-L46)

Quem decide **qual** implementação concreta entra em cada porta é a raiz
de composição, isolada num único lugar:

```python
def get_purchase_ticket_use_case(
    event_repository: EventRepository = Depends(get_event_repository),
    ticket_repository: TicketRepository = Depends(get_ticket_repository),
    payment_gateway: PaymentGateway = Depends(get_payment_gateway),
    event_publisher: EventPublisher = Depends(get_event_publisher),
) -> PurchaseTicketUseCase:
    return PurchaseTicketUseCase(
        event_repository, ticket_repository, payment_gateway, event_publisher
    )
```

[`src/eventflow/interface/api/dependencies.py#L65-L73`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/interface/api/dependencies.py#L65-L73)

**Efeito no código:** trocar o banco (SQLite → outro) ou o gateway de
pagamento exige mudar apenas `dependencies.py` — nenhuma linha de
`purchase_ticket.py` muda, porque o caso de uso nunca dependeu do
concreto, só da abstração.
