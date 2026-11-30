from datetime import UTC, datetime, timedelta

import pytest

from eventflow.application.errors import EventNotFoundError, PaymentFailedError, TicketNotFoundError
from eventflow.application.notifications import EventPublisher
from eventflow.application.use_cases.check_in import CheckInUseCase
from eventflow.application.use_cases.create_event import CreateEventInput, CreateEventUseCase
from eventflow.application.use_cases.purchase_ticket import (
    PurchaseTicketInput,
    PurchaseTicketUseCase,
)
from eventflow.domain.entities import Attendee, EventSoldOutError, InvalidTicketStateError, Ticket
from eventflow.domain.events import TicketPurchased
from eventflow.domain.value_objects import Money, TicketCategory, TicketStatus
from eventflow.infrastructure.payment.mock_payment_gateway import MockPaymentGateway
from eventflow.infrastructure.repositories.in_memory_repository import (
    InMemoryEventRepository,
    InMemoryTicketRepository,
)


def make_attendee() -> Attendee:
    return Attendee(id="att-1", name="Ana", email="ana@example.com")


@pytest.fixture
def event_repository():
    return InMemoryEventRepository()


@pytest.fixture
def ticket_repository():
    return InMemoryTicketRepository()


@pytest.fixture
def event_publisher():
    return EventPublisher()


def create_event(event_repository, capacity: int = 1, days_until_start: int = 5):
    use_case = CreateEventUseCase(event_repository)
    return use_case.execute(
        CreateEventInput(
            name="PyCon Campinas",
            location="Campinas",
            starts_at=datetime.now(UTC) + timedelta(days=days_until_start),
            capacity=capacity,
            base_price=Money.from_reais(100),
        )
    )


def test_create_event_persists_and_returns_event(event_repository):
    event = create_event(event_repository)

    assert event_repository.get_by_id(event.id) is not None
    assert event.tickets_sold == 0


def test_purchase_ticket_happy_path_charges_and_notifies(
    event_repository, ticket_repository, event_publisher
):
    event = create_event(event_repository)
    use_case = PurchaseTicketUseCase(
        event_repository, ticket_repository, MockPaymentGateway(), event_publisher
    )

    ticket = use_case.execute(
        PurchaseTicketInput(
            event_id=event.id, attendee=make_attendee(), category=TicketCategory.STANDARD
        )
    )

    assert ticket.status == TicketStatus.PAID
    assert ticket_repository.get_by_id(ticket.id) is not None
    assert event_repository.get_by_id(event.id).tickets_sold == 1


def test_purchase_ticket_publishes_event_with_ticket_and_attendee_details(
    event_repository, ticket_repository
):
    event = create_event(event_repository)
    subscriber = TicketPurchasedSubscriber()
    event_publisher = EventPublisher()
    event_publisher.subscribe(subscriber)
    attendee = make_attendee()
    use_case = PurchaseTicketUseCase(
        event_repository, ticket_repository, MockPaymentGateway(), event_publisher
    )

    ticket = use_case.execute(
        PurchaseTicketInput(event_id=event.id, attendee=attendee, category=TicketCategory.STANDARD)
    )

    assert len(subscriber.events) == 1
    published_event = subscriber.events[0]
    assert published_event.ticket_id == ticket.id
    assert published_event.event_id == event.id
    assert published_event.attendee_email == attendee.email
    assert published_event.attendee_name == attendee.name


class TicketPurchasedSubscriber:
    def __init__(self):
        self.events: list[TicketPurchased] = []

    def handle(self, event: TicketPurchased) -> None:
        self.events.append(event)


def test_purchase_ticket_raises_when_event_does_not_exist(
    event_repository, ticket_repository, event_publisher
):
    use_case = PurchaseTicketUseCase(
        event_repository, ticket_repository, MockPaymentGateway(), event_publisher
    )

    with pytest.raises(EventNotFoundError):
        use_case.execute(
            PurchaseTicketInput(
                event_id="nao-existe", attendee=make_attendee(), category=TicketCategory.STANDARD
            )
        )


def test_purchase_ticket_raises_when_event_is_sold_out(
    event_repository, ticket_repository, event_publisher
):
    event = create_event(event_repository, capacity=1)
    use_case = PurchaseTicketUseCase(
        event_repository, ticket_repository, MockPaymentGateway(), event_publisher
    )
    use_case.execute(
        PurchaseTicketInput(
            event_id=event.id, attendee=make_attendee(), category=TicketCategory.STANDARD
        )
    )

    with pytest.raises(EventSoldOutError):
        use_case.execute(
            PurchaseTicketInput(
                event_id=event.id, attendee=make_attendee(), category=TicketCategory.STANDARD
            )
        )


def test_purchase_ticket_does_not_consume_capacity_when_payment_fails(
    event_repository, ticket_repository, event_publisher
):
    event = create_event(event_repository, capacity=1)
    failing_gateway = MockPaymentGateway(should_fail=lambda: True)
    use_case = PurchaseTicketUseCase(
        event_repository, ticket_repository, failing_gateway, event_publisher
    )

    with pytest.raises(PaymentFailedError):
        use_case.execute(
            PurchaseTicketInput(
                event_id=event.id, attendee=make_attendee(), category=TicketCategory.STANDARD
            )
        )

    # A vaga nao pode ser consumida quando o pagamento falha.
    assert event_repository.get_by_id(event.id).tickets_sold == 0
    assert ticket_repository.list_by_event(event.id) == []


def test_check_in_marks_ticket_as_checked_in(event_repository, ticket_repository, event_publisher):
    event = create_event(event_repository)
    purchase_use_case = PurchaseTicketUseCase(
        event_repository, ticket_repository, MockPaymentGateway(), event_publisher
    )
    ticket = purchase_use_case.execute(
        PurchaseTicketInput(
            event_id=event.id, attendee=make_attendee(), category=TicketCategory.STANDARD
        )
    )
    check_in_use_case = CheckInUseCase(ticket_repository, event_publisher)

    checked_in_ticket = check_in_use_case.execute(ticket.id)

    assert checked_in_ticket.status == TicketStatus.CHECKED_IN


def test_check_in_raises_when_ticket_does_not_exist(ticket_repository, event_publisher):
    use_case = CheckInUseCase(ticket_repository, event_publisher)

    with pytest.raises(TicketNotFoundError):
        use_case.execute("nao-existe")


def test_check_in_raises_when_ticket_was_never_paid(ticket_repository, event_publisher):
    unpaid_ticket = Ticket(
        id="tkt-1",
        event_id="evt-1",
        attendee=make_attendee(),
        category=TicketCategory.STANDARD,
        price=Money.from_reais(100),
    )
    ticket_repository.save(unpaid_ticket)
    use_case = CheckInUseCase(ticket_repository, event_publisher)

    with pytest.raises(InvalidTicketStateError):
        use_case.execute(unpaid_ticket.id)
