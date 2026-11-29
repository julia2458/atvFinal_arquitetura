# 5. Clean Code

## Nomes claros

Nomes de classe, método e exceção descrevem a regra de negócio sem
precisar de comentário adicional: `EventSoldOutError`,
`EarlyBirdWindowClosedError`, `has_capacity()`,
`resolve_pricing_strategy()`, `CircuitBreakerOpenError`. Quem lê o nome da
exceção já sabe qual condição de negócio ela representa, sem abrir o
corpo da função.

## Funções pequenas, com uma responsabilidade e poucos parâmetros

`CheckInUseCase.execute` recebe um único parâmetro (`ticket_id`) e faz
exatamente quatro coisas, em sequência direta — buscar, validar/transição
de estado (delegada à entidade), persistir, notificar:

```python
def execute(self, ticket_id: str) -> Ticket:
    ticket = self._ticket_repository.get_by_id(ticket_id)
    if ticket is None:
        raise TicketNotFoundError(f"Ingresso {ticket_id} nao encontrado")

    ticket.check_in()  # levanta InvalidTicketStateError se nao estiver pago
    self._ticket_repository.save(ticket)

    self._event_publisher.publish(
        AttendeeCheckedIn(
            ticket_id=ticket.id,
            event_id=ticket.event_id,
            attendee_name=ticket.attendee.name,
        )
    )
    return ticket
```

[`src/eventflow/application/use_cases/check_in.py#L24-L38`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/application/use_cases/check_in.py#L24-L38)

A própria regra de transição de estado (pode ou não fazer check-in) nem
mora aqui — está em `Ticket.check_in()`
(`src/eventflow/domain/entities.py`), o que mantém o caso de uso curto e
de fácil leitura.

## Ausência de duplicação relevante

A resolução de estratégia de preço por categoria usa um dicionário de
registro (ver docs/4-solid.md, seção OCP) em vez de repetir um bloco
`if categoria == X: ... elif categoria == Y: ...` em múltiplos lugares do
sistema — há um único ponto (`resolve_pricing_strategy`) que todo o
restante do código consulta.

## Baixo acoplamento e alta coesão

Tratado em detalhe em docs/3-arquitetura.md e docs/4-solid.md (princípio
DIP): cada módulo em `domain/`, `application/`, `infrastructure/` e
`interface/` tem uma razão de existir coesa, e a dependência entre eles
acontece só através de portas (`domain/ports.py`), nunca de importações
diretas de infraestrutura dentro do domínio ou da aplicação.

## Comentários apenas para explicar o porquê

O docstring de `ResilientPaymentGateway` não descreve *o que* o código
faz linha a linha (isso o próprio código já mostra) — explica *por que*
a classe existe:

```python
"""Padrao transversal de resiliencia (livro, secao 18.4): retry + circuit breaker.

Problema real: o gateway de pagamento e um servico externo — pode falhar de
forma transitoria (timeout de rede, instabilidade momentanea). Sem
tratamento, qualquer falha passageira cancelaria a compra do ingresso.
...
"""
```

[`src/eventflow/infrastructure/payment/resilient_payment_gateway.py#L1-L19`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/infrastructure/payment/resilient_payment_gateway.py#L1-L19)

## Tratamento de erro explícito

`PurchaseTicketUseCase` não deixa uma exceção genérica do gateway de
pagamento vazar para quem chamou o caso de uso — ela é capturada e
traduzida para um erro de aplicação com significado de negócio:

```python
# Tratamento de erro explicito: qualquer falha do gateway (exception de uma
# implementacao crua, ou um PaymentResult.success=False apos retries do
# ResilientPaymentGateway) vira um PaymentFailedError da aplicacao — quem
# chama este caso de uso nunca precisa conhecer detalhes de infraestrutura.
try:
    payment_result = self._payment_gateway.charge(price, reference=ticket.id)
except Exception as exc:
    raise PaymentFailedError(f"Pagamento recusado para o ingresso {ticket.id}: {exc}") from exc

if not payment_result.success:
    raise PaymentFailedError(
        f"Pagamento recusado para o ingresso {ticket.id}: {payment_result.message}"
    )
```

[`src/eventflow/application/use_cases/purchase_ticket.py#L70-L84`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/application/use_cases/purchase_ticket.py#L70-L84)

A camada HTTP (`interface/api/main.py`) depois traduz cada erro de
aplicação em um código de status apropriado (`PaymentFailedError` → 402,
`EventNotFoundError`/`TicketNotFoundError` → 404,
`EventSoldOutError`/`InvalidTicketStateError` → 409,
`CircuitBreakerOpenError` → 503) — nenhum erro de infraestrutura chega
cru até quem consome a API.

## Linter

- **Ferramenta:** [Ruff](https://docs.astral.sh/ruff/), configurado em
  `pyproject.toml` (seções `[tool.ruff]` e `[tool.ruff.lint]`).
- **Regras ligadas:** `E`/`F` (erros do pycodestyle/pyflakes), `I`
  (ordenação de imports), `N` (convenções de nomenclatura PEP 8), `B`
  (bugbear — antipadrões comuns), `SIM` (simplificações), `UP`
  (modernização de sintaxe para Python 3.12). Uma exceção pontual e
  documentada (`B008`) é aplicada só nos arquivos de rotas/dependências da
  API, porque `Depends(...)` em default de argumento é o padrão
  recomendado pelo próprio FastAPI (ver comentário em `pyproject.toml`,
  seção `[tool.ruff.lint.per-file-ignores]`).
- **Comando:** `ruff check .` (lint) e `ruff format --check .`
  (formatação). Em desenvolvimento: `ruff check --fix .` e `ruff format .`.
- **Evidência de que o `main` passa sem erro:** o workflow
  `.github/workflows/ci.yml` roda `ruff check`, `ruff format --check` e
  `pytest` em todo push/PR para o `main` — ver aba "Actions" do
  repositório para o histórico de execuções.

## Testes

- **Como rodar:** `pip install -e ".[dev]"` e depois `pytest -q`.
- **O que cobrem:** domínio (entidades e value objects), a estratégia de
  precificação, Observer/Factory Method de notificação, os dois pares de
  repositório (SQLite e em memória, rodando os mesmos cenários — prova de
  LSP), o decorator de resiliência (retry e circuit breaker) e os casos de
  uso ponta a ponta, incluindo a API REST completa via
  `fastapi.testclient.TestClient` (`tests/test_api.py`).

## Nota sobre refatoração

O catálogo de code smells e técnicas de refatoração do [Refactoring
Guru](https://refactoring.guru/pt-br/refactoring/smells) foi usado como
referência de vocabulário ao revisar o código antes de cada PR (por
exemplo, para evitar "Long Method" e "Primitive Obsession" — daí o value
object `Money` em vez de usar `float`/`int` crus para dinheiro, ver
`src/eventflow/domain/value_objects.py`). Como o EventFlow foi escrito do
zero para este trabalho, não houve um PR específico de "refatoração de
código legado do grupo" com um antes/depois para linkar — o cuidado foi
aplicado já na primeira versão de cada módulo.

