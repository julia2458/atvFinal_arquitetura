"""Notificador por SMS — implementa a porta `Notifier` (domain/ports.py).

Assim como o EmailNotifier, o envio real (ex: via Twilio) e substituido por
um log formatado neste trabalho academico.
"""

from __future__ import annotations

import logging

logger = logging.getLogger("eventflow.notifiers.sms")


class SmsNotifier:
    def send(self, recipient: str, message: str) -> None:
        logger.info("sms enviado para=%s conteudo=%s", recipient, message)
