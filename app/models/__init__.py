"""Define all the database models for the application."""

from app.models.api_key import ApiKey
from app.models.customer import Customer
from app.models.device import Device
from app.models.sla_policy import SlaPolicy
from app.models.ticket import Ticket
from app.models.ticket_event import TicketEvent
from app.models.user import User

__all__ = [
    "ApiKey",
    "Customer",
    "Device",
    "SlaPolicy",
    "Ticket",
    "TicketEvent",
    "User",
]
