# ADR-0003: Organização interna — arquitetura hexagonal (portas e adaptadores)

- **Status:** aceito
- **PR:** [`feat/dominio-core`](https://github.com/julia2458/atvFinal_arquitetura/pulls?q=head%3Afeat%2Fdominio-core)

## Contexto

Dentro do monólito modular (ADR-0001), o grupo precisa de uma forma de
organizar o código que deixe a regra de negócio independente de
framework/banco/canal de notificação, para poder demonstrar o Dependency
Inversion Principle e trocar implementações (ex: repositório SQLite por um
em memória) sem alterar os casos de uso — exigência central do trabalho.

## Decisão

Organizar o código-fonte (`src/eventflow/`) em quatro pastas com uma regra
de dependência em uma única direção:

```text
interface/      -> depende de application e domain
application/    -> depende apenas de domain
domain/         -> nao depende de nenhuma outra camada do projeto
infrastructure/ -> depende de application e domain (implementa as portas)
```

`domain/ports.py` define as interfaces (`EventRepository`,
`TicketRepository`, `Notifier`, `PaymentGateway`,
`DomainEventSubscriber`); `infrastructure/` contém as implementações
concretas; `interface/api/dependencies.py` é a raiz de composição que
decide, em um único lugar, qual implementação concreta entra em cada
porta.

## Alternativas consideradas

1. **Camadas tradicionais (N-tier) sem interfaces**, com os casos de uso
   chamando SQLAlchemy e bibliotecas de notificação diretamente. Descartada:
   embora mais simples de escrever à primeira vista, acopla a regra de
   negócio a detalhes de infraestrutura e torna LSP/DIP impossíveis de
   demonstrar de forma honesta no código.
2. **MVC** (Model-View-Controller). Descartada: o EventFlow não tem
   interface gráfica própria (é uma API), então a separação
   Model/View/Controller não mapeia bem para o problema — "View" não
   existe como conceito aqui, e MVC não separa claramente regra de negócio
   de persistência, que é exatamente o que o grupo precisa isolar.

## Consequências

**Positivas:**

- SOLID fica concreto no código, não só na documentação: ver
  docs/4-solid.md, com trecho de código para cada princípio.
- Testes de domínio/aplicação não dependem de banco nem de framework web
  (ver `tests/test_use_cases.py`, que usa só repositórios em memória).

**Negativas:**

- Mais arquivos e indireção do que um script único resolveria para um
  protótipo descartável — este é o trade-off assumido explicitamente em
  docs/2-qualidade.md, seção 2.4.
- Curva de entrada maior para alguém novo no projeto entender o fluxo
  completo de uma requisição (precisa seguir porta → implementação via a
  raiz de composição).
