"""Fabricas concretas do padrao Factory Method (ver application/notifications.py).

Cada fabrica decide qual implementacao de `Notifier` sera criada. Este
modulo e o unico lugar que conhece as classes concretas de notificador —
o restante do sistema so enxerga `NotifierFactory`/`Notifier`.
"""

from __future__ import annotations

from eventflow.application.notifications import NotifierFactory
from eventflow.domain.ports import Notifier
from eventflow.infrastructure.notifiers.console_notifier import ConsoleNotifier
from eventflow.infrastructure.notifiers.email_notifier import EmailNotifier
from eventflow.infrastructure.notifiers.sms_notifier import SmsNotifier


class EmailNotifierFactory(NotifierFactory):
    def create_notifier(self) -> Notifier:
        return EmailNotifier()


class SmsNotifierFactory(NotifierFactory):
    def create_notifier(self) -> Notifier:
        return SmsNotifier()


class ConsoleNotifierFactory(NotifierFactory):
    def create_notifier(self) -> Notifier:
        return ConsoleNotifier()
