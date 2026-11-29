from eventflow.application.notifications import EventPublisher
from eventflow.domain.events import AttendeeCheckedIn, TicketPurchased
from eventflow.infrastructure.notifiers.factories import (
    ConsoleNotifierFactory,
    EmailNotifierFactory,
    SmsNotifierFactory,
)


class SpyNotifier:
    """Dublê de teste: registra tudo que foi enviado, sem efeito colateral real."""

    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def send(self, recipient: str, message: str) -> None:
        self.sent.append((recipient, message))


def test_event_publisher_notifies_all_subscribers_on_ticket_purchased():
    publisher = EventPublisher()
    email_notifier = SpyNotifier()
    sms_notifier = SpyNotifier()
    publisher.subscribe(_subscriber_with(email_notifier))
    publisher.subscribe(_subscriber_with(sms_notifier))

    publisher.publish(
        TicketPurchased(
            ticket_id="tkt-1",
            event_id="evt-1",
            attendee_email="ana@example.com",
            attendee_name="Ana",
        )
    )

    assert email_notifier.sent == [("ana@example.com", "Ingresso tkt-1 confirmado. Ate breve!")]
    assert sms_notifier.sent == email_notifier.sent


def test_event_publisher_notifies_on_check_in():
    publisher = EventPublisher()
    notifier = SpyNotifier()
    publisher.subscribe(_subscriber_with(notifier))

    publisher.publish(AttendeeCheckedIn(ticket_id="tkt-1", event_id="evt-1", attendee_name="Ana"))

    assert notifier.sent[0][0] == "Ana"
    assert "Check-in realizado" in notifier.sent[0][1]


def test_each_notifier_factory_builds_subscriber_that_reacts_to_events():
    for factory in (EmailNotifierFactory(), SmsNotifierFactory(), ConsoleNotifierFactory()):
        subscriber = factory.build_subscriber()
        # Nao deve levantar excecao — apenas confirma que a fabrica entrega
        # um assinante funcional, independente do canal concreto escolhido.
        subscriber.handle(
            TicketPurchased(
                ticket_id="tkt-1", event_id="evt-1", attendee_email="x@x.com", attendee_name="X"
            )
        )


def _subscriber_with(notifier: SpyNotifier):
    from eventflow.application.notifications import NotifyingSubscriber

    return NotifyingSubscriber(notifier)
