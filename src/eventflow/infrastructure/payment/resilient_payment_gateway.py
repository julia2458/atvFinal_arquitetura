"""Padrao transversal de resiliencia (livro, secao 18.4): retry + circuit breaker.

Problema real: o gateway de pagamento e um servico externo — pode falhar de
forma transitoria (timeout de rede, instabilidade momentanea). Sem
tratamento, qualquer falha passageira cancelaria a compra do ingresso.

`ResilientPaymentGateway` envolve qualquer `PaymentGateway` (aqui, o
`MockPaymentGateway`) e adiciona duas taticas de resiliencia:

1. **Retry com backoff linear**: tenta novamente algumas vezes antes de
   desistir, dando tempo para uma falha passageira se resolver sozinha.
2. **Circuit breaker**: se as falhas se repetirem alem de um limite, para de
   tentar por um tempo (circuito aberto), evitando sobrecarregar um gateway
   que ja esta com problema e falhando rapido para quem chama.

Esta classe tambem implementa a porta `PaymentGateway`, entao para quem a
usa (os casos de uso) e transparente se o gateway por tras e resiliente ou
nao — o mesmo principio de substituicao usado nos repositorios (LSP).
"""

from __future__ import annotations

import time
from collections.abc import Callable

from eventflow.domain.ports import PaymentGateway, PaymentResult
from eventflow.domain.value_objects import Money
from eventflow.infrastructure.payment.circuit_breaker import CircuitBreaker, CircuitBreakerOpenError


class ResilientPaymentGateway:
    def __init__(
        self,
        inner_gateway: PaymentGateway,
        circuit_breaker: CircuitBreaker | None = None,
        max_attempts: int = 3,
        backoff_seconds: float = 0.1,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._inner_gateway = inner_gateway
        self._circuit_breaker = circuit_breaker or CircuitBreaker()
        self._max_attempts = max_attempts
        self._backoff_seconds = backoff_seconds
        self._sleep = sleep

    def charge(self, amount: Money, reference: str) -> PaymentResult:
        if not self._circuit_breaker.allow_request():
            raise CircuitBreakerOpenError(
                f"circuito aberto: cobranca '{reference}' bloqueada sem chamar o gateway"
            )

        last_error: Exception | None = None
        for attempt in range(1, self._max_attempts + 1):
            try:
                result = self._inner_gateway.charge(amount, reference)
            except Exception as exc:  # noqa: BLE001 - qualquer falha do gateway e tratada igual
                last_error = exc
                self._circuit_breaker.record_failure()
                if attempt < self._max_attempts and self._circuit_breaker.allow_request():
                    self._sleep(self._backoff_seconds * attempt)
                continue
            else:
                self._circuit_breaker.record_success()
                return result

        return PaymentResult(success=False, reference=reference, message=str(last_error))
