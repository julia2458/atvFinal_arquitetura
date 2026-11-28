# ADR-0004: Implantação — contêiner único + CI no GitHub Actions

- **Status:** aceito
- **PR:** [`docs/adrs`](https://github.com/julia2458/atvFinal_arquitetura/pulls?q=head%3Adocs%2Fadrs) (Dockerfile adicionado junto com este ADR)

## Contexto

O monólito modular (ADR-0001) precisa de uma forma simples e repetível de
ser empacotado e, no futuro, implantado, além de uma validação automática
de que o `main` continua passando no lint e nos testes a cada mudança —
exigência explícita da atividade (seção 4.4: "um GitHub Actions que rode o
linter em todo PR conta a favor").

## Decisão

- **Empacotamento:** um único `Dockerfile` (raiz do repositório) que
  constrói a aplicação FastAPI e a serve com Uvicorn — um contêiner, um
  processo, consistente com o estilo monólito modular escolhido.
- **Integração contínua:** workflow do GitHub Actions
  (`.github/workflows/ci.yml`) que roda `ruff check`, `ruff format --check`
  e `pytest` em todo push e pull request para o `main`, usado como
  obrigatório na proteção de branch (ver README.md).

## Alternativas consideradas

1. **Implantação serverless** (ex: funções separadas por rota). Descartada:
   fragmentaria a aplicação em unidades de deploy menores sem necessidade
   real — vai contra a decisão de monólito modular (ADR-0001) e adicionaria
   complexidade de cold start e orquestração sem ganho para o escopo do
   trabalho.
2. **Múltiplos contêineres orquestrados (ex: Kubernetes/Compose com um
   serviço por módulo).** Descartada pelo mesmo motivo do ADR-0001: não há
   múltiplos serviços a orquestrar, só um monólito modular; adicionar
   Kubernetes aqui seria complexidade acidental, não essencial.

## Consequências

**Positivas:**

- `docker build . && docker run -p 8000:8000 <imagem>` sobe o sistema
  completo sem instalar Python localmente (ver README.md).
- O CI builda confiança a cada PR: o professor pode ver, no histórico de
  Actions, que o `main` nunca ficou com lint ou teste quebrado por muito
  tempo (critério de avaliação "GitHub").

**Negativas:**

- Um único contêiner concentra todo o processo: um erro fatal não tratado
  derruba a aplicação inteira, sem isolamento de falha por módulo.
- Não há, neste trabalho, um pipeline de deploy automatizado para um
  ambiente real (apenas build/lint/test) — ficaria como próximo passo.
