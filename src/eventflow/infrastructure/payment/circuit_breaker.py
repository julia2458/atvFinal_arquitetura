"""Circuit breaker simples (fechado / aberto / semiaberto).

Usado por `ResilientPaymentGateway` para parar de bater num gateway que ja
demonstrou estar falhando repetidamente, dando a ele tempo para
se recuperar antes de aceitar novas tentativas (ver docs/7-transversal.md).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from enum import Enum, auto


class CircuitState(Enum):
    CLOSED = auto()  # operando normalmente
    OPEN = auto()  # bloqueando chamadas apos falhas consecutivas
    HALF_OPEN = auto()  # testando se o gateway ja se recuperou


class CircuitBreakerOpenError(Exception):
    """Levantada quando o circuito esta aberto e a chamada e bloqueada."""


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout_seconds: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._failure_threshold = failure_threshold
        self._recovery_timeout_seconds = recovery_timeout_seconds
        self._clock = clock
        self._state = CircuitState.CLOSED
        self._consecutive_failures = 0
        self._opened_at: float | None = None

    @property
    def state(self) -> CircuitState:
        if self._state == CircuitState.OPEN and self._recovery_timeout_elapsed():
            self._state = CircuitState.HALF_OPEN
        return self._state

    def allow_request(self) -> bool:
        return self.state != CircuitState.OPEN

    def record_success(self) -> None:
        self._consecutive_failures = 0
        self._state = CircuitState.CLOSED
        self._opened_at = None

    def record_failure(self) -> None:
        self._consecutive_failures += 1
        if self._consecutive_failures >= self._failure_threshold:
            self._state = CircuitState.OPEN
            self._opened_at = self._clock()

    def _recovery_timeout_elapsed(self) -> bool:
        if self._opened_at is None:
            return False
        return (self._clock() - self._opened_at) >= self._recovery_timeout_seconds
