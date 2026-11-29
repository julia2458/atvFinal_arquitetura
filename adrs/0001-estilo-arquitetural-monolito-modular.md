# ADR-0001: Estilo arquitetural — monólito modular

- **Status:** aceito
- **PR:** [`chore/scaffold-projeto`](https://github.com/julia2458/atvFinal_arquitetura/pulls?q=head%3Achore%2Fscaffold-projeto)

## Contexto

O EventFlow precisa ser entregue e avaliado dentro do prazo da disciplina,
por um grupo pequeno, com uma única equipe cuidando de todas as partes do
sistema (cadastro de evento, compra, check-in, notificação, pagamento). Não
há, hoje, necessidade de escalar partes do sistema de forma independente,
nem times diferentes cuidando de cada parte.

## Decisão

Adotar um **monólito modular**: uma única aplicação implantável, mas
organizada internamente em módulos com responsabilidades e fronteiras
claras (domínio, aplicação, infraestrutura, interface — ver ADR-0003).

Usando o vocabulário do capítulo do estilo na literatura adotada:

- **Quando adotar:** domínio de tamanho pequeno/médio, uma única equipe
  cuidando do sistema inteiro, sem necessidade comprovada de escalar partes
  de forma independente — exatamente o cenário do EventFlow (5 pessoas,
  um domínio de eventos/ingressos, prazo curto).
- **Quando evitar:** times grandes e múltiplos precisando publicar de
  forma independente, ou partes do sistema com perfis de carga muito
  diferentes entre si — não é o caso aqui.
- **Custo real:** o monólito modular concentra o processo (ver
  "Consequências negativas" abaixo), mas evita o custo real mais caro na
  fase atual do projeto, que seria a complexidade operacional de
  múltiplos serviços sem nenhum ganho de escalabilidade comprovadamente
  necessário.

## Alternativas consideradas

1. **Microsserviços** (um serviço para eventos, outro para pagamentos,
   outro para notificações). Descartada: o "custo real" de microsserviços
   — service discovery, comunicação de rede entre serviços, consistência
   eventual, múltiplos pipelines de deploy — não se paga para um domínio
   do tamanho do EventFlow nem para uma equipe de 5 pessoas com um prazo de
   dias. "Quando evitar" microsserviços, segundo a literatura adotada,
   inclui justamente domínios pequenos e equipes únicas — o caso aqui.
2. **Monólito em camadas tradicional, sem portas/interfaces** (regras de
   negócio chamando SQLAlchemy e bibliotecas de terceiros diretamente).
   Descartada: acopla a regra de negócio a frameworks e dificulta trocar
   implementação ou testar sem banco — o que vai contra o objetivo da
   disciplina de demonstrar DIP e SOLID no código (ver ADR-0003).

## Consequências

**Positivas:**

- Um único processo para rodar e depurar durante o desenvolvimento e a
  avaliação (ver README.md, seção "Como rodar").
- Chamadas entre módulos internos são chamadas de função, não requisições
  de rede — menor latência (ver docs/2-qualidade.md, atributo de
  desempenho).
- Deploy simples: um único artefato/contêiner (ver ADR-0004).

**Negativas:**

- Não é possível escalar isoladamente só a parte de venda de ingressos em
  um pico de demanda, por exemplo — todo o monólito escala junto.
- Uma falha grave em um módulo (ex: um bug no cálculo de preço) pode, em
  tese, afetar a disponibilidade do processo inteiro, já que tudo roda no
  mesmo processo.
