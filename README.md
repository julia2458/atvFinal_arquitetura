# EventFlow

Plataforma de gestão de eventos e emissão de ingressos digitais: cadastro
de eventos, compra de ingresso com precificação por categoria (padrão,
early bird, VIP), cobrança junto a um gateway de pagamento simulado,
notificação do participante e check-in na entrada.

Trabalho final da disciplina **Padrões e Arquitetura de Software**
(Sistemas de Informação — turma 12452 — 2026-2, PUC-Campinas, professor
Douglas Henrique Siqueira Abreu).

> Os links permanentes para trechos de código citados em `docs/4-solid.md`,
> `docs/5-clean-code.md`, `docs/6-gof.md` e `docs/7-transversal.md` apontam
> para o commit `e7086234ddacdab095f19fce8ae1093524dce871` do `main` —
> o commit mais recente no momento em que a documentação foi finalizada.

## Grupo

- Guilherme Silveira Alves ([@guilherme-alvesz](https://github.com/guilherme-alvesz))
- Isabelly Letícia Horschutz ([@horschutzisabelly](https://github.com/horschutzisabelly))
- Júlia Damária Lupi ([@julia2458](https://github.com/julia2458))
- Marcos Junior ([@devMarcos12](https://github.com/devMarcos12))
- Maysa Gabrielle Rodrigues de Melo ([@maysa-melo](https://github.com/maysa-melo))

## Documentação

Toda a documentação pedida pela atividade está em Markdown neste
repositório:

- [`docs/1-contexto.md`](docs/1-contexto.md)
- [`docs/2-qualidade.md`](docs/2-qualidade.md) — atributos de qualidade (ISO/IEC 25010:2023)
- [`docs/3-arquitetura.md`](docs/3-arquitetura.md) — plano macro/interno, C4, sequência
- [`docs/4-solid.md`](docs/4-solid.md)
- [`docs/5-clean-code.md`](docs/5-clean-code.md)
- [`docs/6-gof.md`](docs/6-gof.md) — Strategy, Factory Method, Observer
- [`docs/7-transversal.md`](docs/7-transversal.md) — resiliência (retry + circuit breaker)
- [`docs/8-conclusao.md`](docs/8-conclusao.md)
- [`adrs/`](adrs/) — 5 Architecture Decision Records
- [`diagrams/`](diagrams/) — fontes Mermaid dos diagramas C4, sequência e classes

## Arquitetura em uma frase

Monólito modular organizado internamente em portas e adaptadores
(domínio → aplicação → infraestrutura → interface) — ver
`docs/3-arquitetura.md` e `adrs/0001-estilo-arquitetural-monolito-modular.md`.

## Como rodar

### Opção 1 — local (Python 3.12+)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

uvicorn eventflow.interface.api.main:app --reload
```

A API sobe em `http://127.0.0.1:8000` — documentação interativa em
`http://127.0.0.1:8000/docs`. O banco SQLite (`eventflow.db`) é criado
automaticamente na primeira execução.

### Opção 2 — Docker

```bash
docker build -t eventflow .
docker run -p 8000:8000 eventflow
```

### Lint e testes

```bash
ruff check .            # lint
ruff format --check .   # formatacao
pytest -q               # 43 testes: dominio, aplicacao, infraestrutura e API
```

## Exemplo de uso (via `curl`)

```bash
# 1. Criar um evento
curl -X POST http://127.0.0.1:8000/events \
  -H "Content-Type: application/json" \
  -d '{"name":"PyCon Campinas","location":"Campinas","starts_at":"2030-01-01T10:00:00Z","capacity":100,"base_price_reais":100.0}'

# 2. Comprar um ingresso (use o "id" retornado acima em <event_id>)
curl -X POST http://127.0.0.1:8000/events/<event_id>/tickets \
  -H "Content-Type: application/json" \
  -d '{"attendee_name":"Ana","attendee_email":"ana@example.com","category":"standard"}'

# 3. Check-in (use o "id" do ingresso retornado acima em <ticket_id>)
curl -X POST http://127.0.0.1:8000/tickets/<ticket_id>/check-in
```

## Como contribuir (fluxo do grupo)

- `main` é protegido: toda mudança entra por Pull Request, revisado por
  outro integrante (quem abre o PR não aprova o próprio PR).
- Uma branch por mudança (`feat/...`, `fix/...`, `docs/...`).
- Estratégia de merge única no projeto: **merge commit** (configurada em
  Settings → General → Pull Requests, com squash e rebase desabilitados).
- O CI (`.github/workflows/ci.yml`) roda lint e testes em todo PR.
