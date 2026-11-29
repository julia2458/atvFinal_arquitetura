from eventflow.domain.value_objects import Money
from eventflow.infrastructure.payment.circuit_breaker import CircuitBreaker, CircuitBreakerOpenError
from eventflow.infrastructure.payment.mock_payment_gateway import MockPaymentGateway
from eventflow.infrastructure.payment.resilient_payment_gateway import ResilientPaymentGateway


class FakeClock:
    """Relogio controlavel manualmente — evita sleeps reais nos testes."""

    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def _no_sleep(_seconds: float) -> None:
    """Substitui time.sleep nos testes para nao esperar de verdade."""


def test_charge_succeeds_on_first_try_when_gateway_is_healthy():
    gateway = ResilientPaymentGateway(MockPaymentGateway(), sleep=_no_sleep)

    result = gateway.charge(Money.from_reais(100), "order-1")

    assert result.success is True


def test_retries_and_eventually_succeeds_after_transient_failures():
    attempts = {"count": 0}

    def should_fail() -> bool:
        attempts["count"] += 1
        return attempts["count"] <= 2  # falha nas 2 primeiras tentativas, sucesso na 3a

    gateway = ResilientPaymentGateway(
        MockPaymentGateway(should_fail=should_fail), max_attempts=3, sleep=_no_sleep
    )

    result = gateway.charge(Money.from_reais(100), "order-2")

    assert result.success is True
    assert attempts["count"] == 3


def test_returns_failure_result_after_exhausting_all_attempts():
    gateway = ResilientPaymentGateway(
        MockPaymentGateway(should_fail=lambda: True), max_attempts=3, sleep=_no_sleep
    )

    result = gateway.charge(Money.from_reais(100), "order-3")

    assert result.success is False
    assert "gateway indisponivel" in result.message


def test_circuit_breaker_opens_after_threshold_and_blocks_subsequent_calls():
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=10, clock=clock)
    gateway = ResilientPaymentGateway(
        MockPaymentGateway(should_fail=lambda: True),
        circuit_breaker=breaker,
        max_attempts=1,
        sleep=_no_sleep,
    )

    gateway.charge(Money.from_reais(100), "order-4")  # falha 1
    gateway.charge(Money.from_reais(100), "order-5")  # falha 2 -> abre o circuito

    try:
        gateway.charge(Money.from_reais(100), "order-6")
        raised = False
    except CircuitBreakerOpenError:
        raised = True

    assert raised is True


def test_circuit_breaker_closes_again_after_recovery_timeout():
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=1, recovery_timeout_seconds=10, clock=clock)
    healthy_after_recovery = {"recovered": False}

    def should_fail() -> bool:
        return not healthy_after_recovery["recovered"]

    gateway = ResilientPaymentGateway(
        MockPaymentGateway(should_fail=should_fail),
        circuit_breaker=breaker,
        max_attempts=1,
        sleep=_no_sleep,
    )

    gateway.charge(Money.from_reais(100), "order-7")  # falha -> abre o circuito
    assert breaker.allow_request() is False

    clock.advance(11)  # passa do recovery_timeout_seconds
    healthy_after_recovery["recovered"] = True

    result = gateway.charge(Money.from_reais(100), "order-8")

    assert result.success is True
