# ADR-0002: Persistência com SQLite/SQLAlchemy atrás do padrão Repository

- **Status:** aceito
- **PR:** [`feat/persistencia-repository`](https://github.com/julia2458/atvFinal_arquitetura/pulls?q=head%3Afeat%2Fpersistencia-repository)

## Contexto

O sistema precisa persistir eventos e ingressos entre reinicializações, ser
fácil de rodar localmente (inclusive pelo professor, ao avaliar o `main`
via README) e permitir testar os casos de uso sem depender de um banco de
dados real de pé.

## Decisão

Usar **SQLite via SQLAlchemy 2.0** como armazenamento de produção/avaliação
do MVP, acessado exclusivamente através de implementações concretas das
portas `EventRepository`/`TicketRepository`
(`src/eventflow/domain/ports.py`). Os casos de uso nunca importam
SQLAlchemy diretamente — apenas a porta.

## Alternativas consideradas

1. **PostgreSQL.** Descartada para este trabalho: exigiria um serviço de
   banco externo rodando (Docker Compose ou serviço gerenciado) só para o
   professor conseguir rodar e avaliar o `main`, aumentando o atrito de
   avaliação sem benefício real no escopo atual (não há concorrência de
   escrita nem volume que justifiquem um banco cliente-servidor).
2. **Persistência em arquivo JSON/CSV manual.** Descartada: exigiria
   escrever manualmente serialização, controle de concorrência de escrita
   em arquivo e consultas (ex: listar ingressos por evento), reinventando
   o que um banco relacional simples já resolve, sem ganhar nada em troca.

## Consequências

**Positivas:**

- Zero infraestrutura externa: `pip install -e ".[dev]"` e o banco
  (`eventflow.db`) é criado automaticamente na primeira execução
  (`infrastructure/db.py`).
- Por estar atrás da porta `EventRepository`/`TicketRepository`, os testes
  usam uma implementação em memória equivalente sem exigir SQLite
  instalado nem arquivos de banco temporários no disco
  (`infrastructure/repositories/in_memory_repository.py`).

**Negativas:**

- SQLite não é adequado para alta concorrência de escrita em produção —
  se o EventFlow precisasse escalar de verdade, a migração para Postgres
  seria necessária (o que a porta `EventRepository` já deixa barato: basta
  uma nova implementação, sem tocar nos casos de uso).
- Menos recursos de banco avançados (ex: tipos nativos JSON, extensões)
  disponíveis se o domínio crescer.
