"""Test the User Model.

Just checking the __repr__ at this time.
"""

from datetime import date

from app.models.customer import Customer
from app.models.device import Device
from app.models.enums import TicketEventType
from app.models.sla_policy import SlaPolicy
from app.models.ticket import Ticket
from app.models.ticket_event import TicketEvent
from app.models.user import User


class TestUserModel:
    """Test the User Model."""

    def test_repr(self) -> None:
        """Test the __repr__ method."""
        user = User(
            id=1, email="test@test.com", first_name="test", last_name="user"
        )

        assert repr(user) == 'User(1, "test user")'


class TestTicketDomainModels:
    """Test the __repr__ of the ticket domain models."""

    def test_customer_repr(self) -> None:
        """Test the Customer __repr__ method."""
        customer = Customer(id=1, name="acme")

        assert repr(customer) == 'Customer(1, "acme")'

    def test_device_repr(self) -> None:
        """Test the Device __repr__ method."""
        device = Device(
            id=1, serial_number="SN-1", purchase_date=date(2025, 1, 1)
        )

        assert repr(device) == 'Device(1, "SN-1")'

    def test_sla_policy_repr(self) -> None:
        """Test the SlaPolicy __repr__ method."""
        policy = SlaPolicy(id=1, name="standard")

        assert repr(policy) == 'SlaPolicy(1, "standard")'

    def test_ticket_repr(self) -> None:
        """Test the Ticket __repr__ method."""
        ticket = Ticket(id=1, ticket_number="T-1")

        assert repr(ticket) == 'Ticket(1, "T-1")'

    def test_ticket_event_repr(self) -> None:
        """Test the TicketEvent __repr__ method."""
        event = TicketEvent(id=1, event_type=TicketEventType.created)

        assert repr(event) == "TicketEvent(1, created)"
