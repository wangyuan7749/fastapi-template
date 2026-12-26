# ruff: noqa: S106
"""Integration tests for the ticket domain models."""

from datetime import date

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.customer import Customer
from app.models.device import Device
from app.models.enums import (
    RoleType,
    TicketEventType,
    TicketPriority,
    TicketStatus,
)
from app.models.sla_policy import SlaPolicy
from app.models.ticket import Ticket
from app.models.ticket_event import TicketEvent
from app.models.user import User


def make_customer(name: str, email: str) -> Customer:
    """Return a customer instance with the given name and email."""
    return Customer(name=name, email=email)


def make_device(
    customer: Customer, serial_number: str, model: str = "Model X"
) -> Device:
    """Return a device instance owned by the given customer."""
    return Device(
        customer=customer,
        serial_number=serial_number,
        model=model,
        purchase_date=date(2025, 1, 1),
        warranty_months=12,
    )


@pytest.mark.integration
class TestTicketRelationships:
    """Test the relationship chain of the ticket domain models."""

    @pytest.mark.asyncio
    async def test_full_relationship_chain(
        self, test_db: AsyncSession
    ) -> None:
        """Test that related models persist and map FKs on flush."""
        customer = make_customer("Acme", "acme@ticket.test")
        device = make_device(customer, "SN-CHAIN-1")
        agent = User(
            email="agent@ticket.test",
            password="test12345!",
            first_name="Test",
            last_name="Agent",
            role=RoleType.agent,
        )
        ticket = Ticket(ticket_number="T-CHAIN-1")
        event = TicketEvent(event_type=TicketEventType.created)

        ticket.customer = customer
        ticket.device = device
        ticket.assignee = agent
        ticket.events.append(event)
        event.actor = agent

        test_db.add_all([customer, device, agent, ticket, event])
        await test_db.flush()

        assert event.ticket_id == ticket.id
        assert event.actor_id == agent.id

        # Re-query from the database to verify what was actually persisted.
        result = await test_db.execute(
            select(Ticket)
            .options(
                selectinload(Ticket.customer),
                selectinload(Ticket.device),
                selectinload(Ticket.assignee),
                selectinload(Ticket.events),
            )
            .where(Ticket.id == ticket.id)
        )
        loaded = result.scalar_one()

        assert loaded.customer.id == customer.id
        assert loaded.device.id == device.id
        assert loaded.assignee.id == agent.id
        assert [e.id for e in loaded.events] == [event.id]

        # Reverse relationships must find the ticket as well.
        result = await test_db.execute(
            select(Customer)
            .options(selectinload(Customer.customer_tickets))
            .where(Customer.id == customer.id)
        )
        loaded_customer = result.scalar_one()
        assert [t.id for t in loaded_customer.customer_tickets] == [ticket.id]

        result = await test_db.execute(
            select(Device)
            .options(selectinload(Device.device_tickets))
            .where(Device.id == device.id)
        )
        loaded_device = result.scalar_one()
        assert [t.id for t in loaded_device.device_tickets] == [ticket.id]

    @pytest.mark.asyncio
    async def test_duplicate_serial_number_rejected(
        self, test_db: AsyncSession
    ) -> None:
        """Test that a serial number cannot be reused across customers."""
        customer_a = make_customer("Alpha", "alpha@ticket.test")
        customer_b = make_customer("Beta", "beta@ticket.test")
        device_a = make_device(customer_a, "SN-DUP-1")

        # First device with this serial number is accepted.
        test_db.add_all([customer_a, device_a])
        await test_db.flush()

        # A second device with the same serial number is rejected,
        # even though it belongs to a different customer.
        device_b = make_device(customer_b, "SN-DUP-1")
        test_db.add_all([customer_b, device_b])
        with pytest.raises(IntegrityError, match="Duplicate entry"):
            await test_db.flush()

    @pytest.mark.asyncio
    async def test_ticket_device_of_other_customer_rejected(
        self, test_db: AsyncSession
    ) -> None:
        """Test that a ticket cannot reference another customer's device."""
        customer_a = make_customer("Alpha", "alpha2@ticket.test")
        customer_b = make_customer("Beta", "beta2@ticket.test")
        device_b = make_device(customer_b, "SN-CROSS-1")

        test_db.add_all([customer_a, customer_b, device_b])
        await test_db.flush()

        # Column assignment on purpose: relationship sync would rewrite
        # customer_id and hide the constraint violation.
        ticket = Ticket(
            ticket_number="T-CROSS-1",
            customer_id=customer_a.id,
            device_id=device_b.id,
        )
        test_db.add(ticket)
        with pytest.raises(
            IntegrityError, match="foreign key constraint fails"
        ):
            await test_db.flush()

    @pytest.mark.asyncio
    async def test_ticket_device_of_own_customer_accepted(
        self, test_db: AsyncSession
    ) -> None:
        """Test that a ticket for an own customer's device is stored."""
        customer = make_customer("Alpha", "alpha3@ticket.test")
        device = make_device(customer, "SN-OK-1")

        test_db.add_all([customer, device])
        await test_db.flush()

        ticket = Ticket(
            ticket_number="T-OK-1",
            customer_id=customer.id,
            device_id=device.id,
        )
        test_db.add(ticket)
        await test_db.flush()

        assert ticket.customer_id == customer.id
        assert ticket.device_id == device.id


@pytest.mark.integration
class TestTicketEnumValues:
    """Test that enum values survive the database round-trip."""

    @pytest.mark.parametrize("role", list(RoleType))
    @pytest.mark.asyncio
    async def test_user_role_round_trip(
        self, test_db: AsyncSession, role: RoleType
    ) -> None:
        """Test that each user role persists and reads back unchanged."""
        user = User(
            email=f"{role.name}@ticket.test",
            password="test12345!",
            first_name="Test",
            last_name="User",
            role=role,
        )
        test_db.add(user)
        await test_db.flush()
        await test_db.refresh(user)

        assert user.role == role

    @pytest.mark.parametrize("status", list(TicketStatus))
    @pytest.mark.asyncio
    async def test_ticket_status_round_trip(
        self, test_db: AsyncSession, status: TicketStatus
    ) -> None:
        """Test that each ticket status persists and reads back unchanged."""
        customer = make_customer("Acme", f"acme-{status.name}@ticket.test")
        device = make_device(customer, f"SN-STATUS-{status.name}")
        ticket = Ticket(
            ticket_number=f"T-STATUS-{status.name}",
            customer=customer,
            device=device,
            status=status,
        )
        test_db.add_all([customer, device, ticket])
        await test_db.flush()
        await test_db.refresh(ticket)

        assert ticket.status == status

    @pytest.mark.parametrize("priority", list(TicketPriority))
    @pytest.mark.asyncio
    async def test_ticket_priority_round_trip(
        self, test_db: AsyncSession, priority: TicketPriority
    ) -> None:
        """Test that each ticket priority persists and reads back unchanged."""
        customer = make_customer("Acme", f"acme-{priority.name}@ticket.test")
        device = make_device(customer, f"SN-PRIORITY-{priority.name}")
        ticket = Ticket(
            ticket_number=f"T-PRIORITY-{priority.name}",
            customer=customer,
            device=device,
            priority=priority,
        )
        test_db.add_all([customer, device, ticket])
        await test_db.flush()
        await test_db.refresh(ticket)

        assert ticket.priority == priority

    @pytest.mark.parametrize("priority", list(TicketPriority))
    @pytest.mark.asyncio
    async def test_sla_policy_priority_round_trip(
        self, test_db: AsyncSession, priority: TicketPriority
    ) -> None:
        """Test that each SLA policy priority persists unchanged."""
        policy = SlaPolicy(
            name=f"SLA-{priority.name}",
            priority=priority,
            first_response_minutes=30,
            resolution_minutes=240,
        )
        test_db.add(policy)
        await test_db.flush()
        await test_db.refresh(policy)

        assert policy.priority == priority

    @pytest.mark.asyncio
    async def test_ticket_server_defaults(
        self, test_db: AsyncSession
    ) -> None:
        """Test that status and priority server defaults are applied."""
        customer = make_customer("Acme", "acme-defaults@ticket.test")
        device = make_device(customer, "SN-DEFAULTS-1")
        ticket = Ticket(
            ticket_number="T-DEFAULTS-1",
            customer=customer,
            device=device,
        )
        test_db.add_all([customer, device, ticket])
        await test_db.flush()
        await test_db.refresh(ticket)

        assert ticket.status == TicketStatus.new
        assert ticket.priority == TicketPriority.normal
