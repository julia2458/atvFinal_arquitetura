"""Erros de aplicacao — tratamento de erro explicito (ver docs/5-clean-code.md).

Cada caso de uso levanta um erro especifico em vez de deixar excecoes
genericas (KeyError, ValueError) vazarem para a camada de interface, que
decide como traduzir cada um em uma resposta HTTP (ver
interface/api/routers)."""

from __future__ import annotations


class EventNotFoundError(Exception):
    pass


class TicketNotFoundError(Exception):
    pass


class PaymentFailedError(Exception):
    pass
