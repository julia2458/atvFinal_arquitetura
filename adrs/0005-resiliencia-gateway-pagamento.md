# ADR-0005: Resiliência no gateway de pagamento (retry + circuit breaker)

- **Status:** aceito
- **PR:** [`feat/resiliencia-pagamento`](https://github.com/julia2458/atvFinal_arquitetura/pulls?q=head%3Afeat%2Fresiliencia-pagamento)

## Contexto

A cobrança do ingresso depende de um gateway de pagamento externo (aqui,
simulado por `MockPaymentGateway`). Serviços externos falham de forma
transitória — timeout de rede, instabilidade momentânea — e o sistema
precisa decidir o que fazer quando isso acontece, em vez de deixar a falha
vazar direto para quem está comprando o ingresso.

## Decisão

Envolver o `PaymentGateway` real com `ResilientPaymentGateway`
(`src/eventflow/infrastructure/payment/resilient_payment_gateway.py`), que
aplica duas táticas, descritas no livro-texto nos itens de resiliência
(seção 18.4):

1. **Retry com backoff linear**: até 3 tentativas por padrão, com uma
   pequena espera crescente entre elas.
2. **Circuit breaker** (`circuit_breaker.py`): após um número configurável
   de falhas consecutivas, o circuito abre e novas chamadas falham
   imediatamente (sem nem tentar o gateway) até um tempo de recuperação
   passar — evitando sobrecarregar um gateway já instável.

`PurchaseTicketUseCase` depende apenas da porta `PaymentGateway`
(`domain/ports.py`) — não sabe se está recebendo a versão resiliente ou
não, o que mantém o caso de uso simples e testável isoladamente.

## Alternativas consideradas

1. **Deixar a falha propagar e pedir para o usuário tentar comprar de
   novo manualmente.** Descartada: empurra para o participante um problema
   que o sistema pode resolver sozinho na maioria dos casos (falha
   transitória), piorando a experiência de compra sem necessidade.
2. **Fila assíncrona de pagamentos** (a compra entra em uma fila e é
   processada depois, de forma assíncrona). Descartada para o escopo deste
   trabalho: exigiria um broker de mensageria e tornaria a resposta da
   compra assíncrona (o participante não saberia na hora se o ingresso foi
   confirmado), uma mudança de UX maior do que o problema (falhas
   transitórias pontuais) justifica aqui.

## Consequências

**Positivas:**

- Falhas isoladas do gateway não derrubam a compra (ver
  `tests/test_resilient_payment_gateway.py::test_retries_and_eventually_succeeds_after_transient_failures`).
- O circuito aberto protege o sistema (e o gateway externo) de continuar
  batendo em um serviço já sabidamente instável.

**Negativas:**

- Mais uma classe e mais um nível de indireção entre o caso de uso e o
  gateway real.
- Retries adicionam latência perceptível no caminho de falha (o participante
  espera mais antes de saber que a compra falhou, no pior caso).
- O circuito aberto pode recusar uma tentativa de compra que teria dado
  certo, caso o gateway já tenha se recuperado mas o tempo de recuperação
  configurado ainda não tenha passado (falso negativo temporário).
