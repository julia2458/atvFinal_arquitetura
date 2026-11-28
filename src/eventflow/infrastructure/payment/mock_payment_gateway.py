"""Gateway de pagamento simulado — implementa a porta `PaymentGateway`.

Nao existe integracao real com nenhuma adquirente neste trabalho. O
`should_fail` injetavel permite simular falhas transitorias (timeout,
indisponibilidade momentanea) de forma deterministica nos testes do
decorator de resiliencia (ver resilient_payment_gateway.py).
"""

from __future__ import annotations

from collections.abc import Callable

from eventflow.domain.ports import PaymentResult
from eventflow.domain.value_objects import Money


class PaymentGatewayError(Exception):
    """Falha ao processar a cobranca no gateway (transitoria, em principio)."""


class MockPaymentGateway:
    def __init__(self, should_fail: Callable[[], bool] | None = None) -> None:
        self._should_fail = should_fail or (lambda: False)

    def charge(self, amount: Money, reference: str) -> PaymentResult:
        if self._should_fail():
            raise PaymentGatewayError(f"gateway indisponivel ao cobrar {amount} ({reference})")
        return PaymentResult(success=True, reference=reference)
