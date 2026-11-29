# 7. Padrão transversal — Resiliência (retry + circuit breaker)

## Onde está no código

- `src/eventflow/infrastructure/payment/circuit_breaker.py` —
  `CircuitBreaker`, com os três estados (fechado, aberto, semiaberto).
- `src/eventflow/infrastructure/payment/resilient_payment_gateway.py` —
  `ResilientPaymentGateway`, que envolve qualquer `PaymentGateway`
  (`domain/ports.py`) com retry com backoff linear e o circuit breaker.
- Ligado na raiz de composição: `get_payment_gateway()` em
  `src/eventflow/interface/api/dependencies.py` é o único lugar onde o
  `MockPaymentGateway` "cru" é envolvido pela versão resiliente antes de
  chegar em `PurchaseTicketUseCase`.
- Decisão registrada em [ADR-0005](../adrs/0005-resiliencia-gateway-pagamento.md).
- Testes dedicados: `tests/test_resilient_payment_gateway.py` (retry bem
  sucedido após falhas transitórias, falha definitiva após esgotar
  tentativas, abertura do circuito após falhas consecutivas, e fechamento
  do circuito após o tempo de recuperação).

```python
def charge(self, amount: Money, reference: str) -> PaymentResult:
    if not self._circuit_breaker.allow_request():
        raise CircuitBreakerOpenError(
            f"circuito aberto: cobranca '{reference}' bloqueada sem chamar o gateway"
        )

    last_error: Exception | None = None
    for attempt in range(1, self._max_attempts + 1):
        try:
            result = self._inner_gateway.charge(amount, reference)
        except Exception as exc:
            last_error = exc
            self._circuit_breaker.record_failure()
            if attempt < self._max_attempts and self._circuit_breaker.allow_request():
                self._sleep(self._backoff_seconds * attempt)
            continue
        else:
            self._circuit_breaker.record_success()
            return result

    return PaymentResult(success=False, reference=reference, message=str(last_error))
```

[`src/eventflow/infrastructure/payment/resilient_payment_gateway.py#L44-L63`](https://github.com/julia2458/atvFinal_arquitetura/blob/e7086234ddacdab095f19fce8ae1093524dce871/src/eventflow/infrastructure/payment/resilient_payment_gateway.py#L44-L63)

## Por que o sistema precisa dele

O passo de cobrança do ingresso depende de um serviço externo (o gateway
de pagamento). Serviços externos falham de forma transitória — timeout de
rede, instabilidade momentânea — e, sem tratamento, **qualquer falha
passageira cancelaria a compra de um ingresso que, na prática, poderia ter
sido concluída com uma segunda tentativa**. Pior: se o gateway externo
estiver realmente fora do ar, continuar tentando a cada compra nova
sobrecarrega ainda mais um serviço que já está com problema, e cada
participante esperaria o tempo cheio de timeout a cada tentativa de
compra.

O retry resolve o primeiro problema (falha isolada e passageira); o
circuit breaker resolve o segundo (parar de insistir enquanto o gateway
está claramente fora do ar, falhando rápido para quem está comprando em
vez de fazer todo mundo esperar o mesmo timeout repetidamente).

Esta é a categoria "resiliência" do padrão transversal pedido pela
atividade (livro, seção 18.4), escolhida em vez de API gateway/BFF,
observabilidade, estrangulamento ou RAG/agentes — nenhuma dessas outras
categorias se aplica ao EventFlow, que não tem múltiplos clientes de API
nem sistema legado a conter (ver docs/1-contexto.md, "Escopo").
