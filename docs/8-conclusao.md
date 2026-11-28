# 8. Conclusão

## O que funcionou

- Isolar o domínio atrás de portas (`domain/ports.py`) tornou trivial testar
  os casos de uso sem banco de dados real: toda a suíte de 43 testes roda
  em menos de 2 segundos, usando repositórios em memória.
- O padrão Strategy para precificação deixou claro, no código e na
  conversa do grupo, o que mudava (a regra de desconto) e o que não mudava
  (o fluxo de compra) a cada nova categoria de ingresso discutida.
- Separar o gateway de pagamento "cru" (`MockPaymentGateway`) do decorator
  de resiliência (`ResilientPaymentGateway`) permitiu testar cada
  preocupação isoladamente — retry e circuit breaker têm testes próprios,
  sem precisar simular um gateway de pagamento completo.

## O que não funcionou / limitações

- O prazo apertado do trabalho não deixou espaço para implementar
  autenticação de verdade nem para integrar um gateway de pagamento real
  (mesmo que em sandbox) — o grupo optou por simular essas peças
  explicitamente, deixando isso registrado como escopo de fora
  (docs/1-contexto.md).
- O modelo de `Attendee` é simplificado (vive embutido no ingresso, sem um
  cadastro próprio de participantes); num sistema real isso provavelmente
  precisaria de uma entidade e repositório dedicados.
- A parte de documentação/ADRs foi escrita depois do código, por causa do
  prazo — o ideal teria sido registrar os ADRs no momento de cada decisão,
  não ao final.

## O que o grupo faria diferente

- Começar os ADRs junto com o primeiro commit de cada decisão, em vez de
  reconstituí-los depois a partir do código já pronto.
- Reservar tempo específico para cada integrante revisar pelo menos um PR
  de uma parte do sistema que não escreveu, para entender o projeto como
  um todo e não só a parte que implementou.
- Com mais tempo, adicionar observabilidade (logs estruturados, métricas)
  como um segundo padrão transversal, além da resiliência.

## Referências

- ISO/IEC 25010:2023 — *Systems and software engineering — Systems and
  software Quality Requirements and Evaluation (SQuaRE) — Product quality
  model*. ISO/IEC, 2023.
- SHVETS, Alexander. *Design Patterns* (catálogo). Refactoring.Guru, 2024.
  Disponível em: <https://refactoring.guru/pt-br/design-patterns/>.
- SHVETS, Alexander. *Code Smells e técnicas de refatoração* (catálogo).
  Refactoring.Guru, 2024. Disponível em:
  <https://refactoring.guru/pt-br/refactoring/smells>.
- Documentação oficial do FastAPI. Disponível em:
  <https://fastapi.tiangolo.com/>.
- Documentação oficial do SQLAlchemy 2.0. Disponível em:
  <https://docs.sqlalchemy.org/en/20/>.
- Documentação oficial do Ruff. Disponível em: <https://docs.astral.sh/ruff/>.

> **Pendência do grupo:** incluir aqui a referência completa (autor,
> título, ano, link ou editora) do livro-texto indicado pelo professor
> para a disciplina, usado como base dos capítulos citados ao longo desta
> documentação (atributos de qualidade, estilos arquiteturais, ADRs e
> padrões transversais).
