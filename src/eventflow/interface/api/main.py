"""Ponto de entrada da API FastAPI.

Os exception handlers abaixo sao o unico lugar que traduz erros de
dominio/aplicacao em codigos HTTP — os casos de uso nunca sabem que estao
sendo chamados a partir de uma API REST (ver docs/3-arquitetura.md).
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from eventflow.application.errors import EventNotFoundError, PaymentFailedError, TicketNotFoundError
from eventflow.domain.entities import EventSoldOutError, InvalidTicketStateError
from eventflow.infrastructure.payment.circuit_breaker import CircuitBreakerOpenError
from eventflow.interface.api.routers import checkin, events, tickets

app = FastAPI(
    title="EventFlow",
    description="Plataforma de gestao de eventos e emissao de ingressos digitais",
    version="0.1.0",
)

app.include_router(events.router)
app.include_router(tickets.router)
app.include_router(checkin.router)


def _error_response(status_code: int, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": str(exc)})


@app.exception_handler(EventNotFoundError)
@app.exception_handler(TicketNotFoundError)
async def handle_not_found(_request: Request, exc: Exception) -> JSONResponse:
    return _error_response(404, exc)


@app.exception_handler(EventSoldOutError)
@app.exception_handler(InvalidTicketStateError)
async def handle_conflict(_request: Request, exc: Exception) -> JSONResponse:
    return _error_response(409, exc)


@app.exception_handler(PaymentFailedError)
async def handle_payment_failed(_request: Request, exc: Exception) -> JSONResponse:
    return _error_response(402, exc)


@app.exception_handler(CircuitBreakerOpenError)
async def handle_circuit_breaker_open(_request: Request, exc: Exception) -> JSONResponse:
    return _error_response(503, exc)


@app.get("/health", tags=["observabilidade"])
async def health() -> dict[str, str]:
    """Health check simples — usado por orquestradores/monitoramento."""
    return {"status": "ok"}
