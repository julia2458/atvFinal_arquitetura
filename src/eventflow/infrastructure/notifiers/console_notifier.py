"""Notificador de console — usado em desenvolvimento e nos testes.

Implementa a porta `Notifier` (ver domain/ports.py) sem depender de nenhum
servico externo, o que a torna util tambem como "adapter" padrao para
ambientes sem credenciais de email/SMS configuradas.
"""

from __future__ import annotations


class ConsoleNotifier:
    def send(self, recipient: str, message: str) -> None:
        print(f"[console] para={recipient}: {message}")
