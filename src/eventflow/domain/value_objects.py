"""Value objects do dominio do EventFlow.

Value objects sao imutaveis e comparados por valor, nao por identidade.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


@dataclass(frozen=True, slots=True)
class Money:
    """Representa um valor monetario em centavos, para evitar erros de ponto flutuante."""

    cents: int
    currency: str = "BRL"

    def __post_init__(self) -> None:
        if self.cents < 0:
            raise ValueError("Money nao pode ser negativo")

    @classmethod
    def from_reais(cls, reais: float, currency: str = "BRL") -> Money:
        return cls(cents=round(reais * 100), currency=currency)

    def __add__(self, other: Money) -> Money:
        self._assert_same_currency(other)
        return Money(self.cents + other.cents, self.currency)

    def __sub__(self, other: Money) -> Money:
        self._assert_same_currency(other)
        return Money(max(self.cents - other.cents, 0), self.currency)

    def percentage(self, percent: float) -> Money:
        return Money(round(self.cents * percent / 100), self.currency)

    def _assert_same_currency(self, other: Money) -> None:
        if self.currency != other.currency:
            raise ValueError(f"Moedas incompativeis: {self.currency} != {other.currency}")

    def __str__(self) -> str:
        return f"{self.currency} {self.cents / 100:.2f}"


class TicketCategory(Enum):
    """Categoria do ingresso — usada pela PricingStrategy (ver application/pricing.py)."""

    STANDARD = auto()
    EARLY_BIRD = auto()
    VIP = auto()


class TicketStatus(Enum):
    RESERVED = auto()
    PAID = auto()
    CHECKED_IN = auto()
    CANCELLED = auto()
