"""Notificador por email — implementa a porta `Notifier` (domain/ports.py).

Neste trabalho, o envio real por SMTP e substituido por um log formatado,
para manter o projeto executavel sem credenciais externas. A integracao
real entraria apenas aqui, sem afetar quem depende da porta `Notifier`.
"""

from __future__ import annotations

import logging

logger = logging.getLogger("eventflow.notifiers.email")


class EmailNotifier:
    def send(self, recipient: str, message: str) -> None:
        logger.info("email enviado para=%s conteudo=%s", recipient, message)
