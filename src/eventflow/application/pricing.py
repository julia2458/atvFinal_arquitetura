"""Calculo do preco do ingresso — padrao Strategy (GoF, categoria Comportamental).

Problema real: cada categoria de ingresso (padrao, early bird, VIP) calcula o
preco final de um jeito diferente, e novas categorias (ex: "estudante",
"lote 3") vao continuar aparecendo ao longo do projeto. Se essa logica fosse
um `if/elif` dentro do caso de uso de compra, toda nova categoria exigiria
editar `PurchaseTicketUseCase` — violando o Open/Closed Principle.

Com Strategy, `PurchaseTicketUseCase` so conhece a interface `PricingStrategy`
(injetada via `PricingStrategyResolver`). Adicionar uma categoria nova =
criar uma classe nova e registrar no resolver; nenhum codigo existente muda
(ver docs/4-solid.md, secao OCP, e docs/6-gof.md, secao Strategy).
"""

from __future__ import annotations

from datetime import datetime
from typing import Protocol

from eventflow.domain.entities import Event
from eventflow.domain.value_objects import Money, TicketCategory


class EarlyBirdWindowClosedError(Exception):
    """Levantada quando se tenta comprar um ingresso early bird fora do prazo."""


class PricingStrategy(Protocol):
    """Interface do padrao Strategy: calcula o preco final de um ingresso."""

    def calculate_price(self, event: Event, reference: datetime) -> Money: ...


class StandardPricingStrategy:
    """Preco cheio, sem desconto nem sobretaxa."""

    def calculate_price(self, event: Event, reference: datetime) -> Money:
        return event.base_price


class EarlyBirdPricingStrategy:
    """20% de desconto, valido apenas ate `days_before` dias do evento."""

    def __init__(self, discount_percent: float = 20.0, days_before: int = 30) -> None:
        self._discount_percent = discount_percent
        self._days_before = days_before

    def calculate_price(self, event: Event, reference: datetime) -> Money:
        if not event.is_early_bird_window(reference, days_before=self._days_before):
            raise EarlyBirdWindowClosedError(
                f"Janela de early bird encerrada para o evento '{event.name}'"
            )
        return event.base_price - event.base_price.percentage(self._discount_percent)


class VipPricingStrategy:
    """Sobretaxa fixa de 50% — inclui acesso a area VIP e brindes."""

    def __init__(self, surcharge_percent: float = 50.0) -> None:
        self._surcharge_percent = surcharge_percent

    def calculate_price(self, event: Event, reference: datetime) -> Money:
        return event.base_price + event.base_price.percentage(self._surcharge_percent)


_STRATEGIES: dict[TicketCategory, PricingStrategy] = {
    TicketCategory.STANDARD: StandardPricingStrategy(),
    TicketCategory.EARLY_BIRD: EarlyBirdPricingStrategy(),
    TicketCategory.VIP: VipPricingStrategy(),
}


def resolve_pricing_strategy(category: TicketCategory) -> PricingStrategy:
    """Resolve a estrategia de precificacao para uma categoria de ingresso.

    Para adicionar uma nova categoria, basta criar uma nova classe que
    implemente `PricingStrategy` e registra-la aqui — nenhum outro ponto do
    sistema precisa mudar (OCP).
    """
    try:
        return _STRATEGIES[category]
    except KeyError as exc:
        raise ValueError(f"Nenhuma estrategia de preco registrada para {category}") from exc
