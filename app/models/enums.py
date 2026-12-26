# pylint: disable=invalid-name
"""Define Enums for this project."""

from enum import Enum


class RoleType(Enum):
    """Contains the different role types users can have."""

    user = "user"
    admin = "admin"
    agent = "agent"
    lead = "lead"


class TicketStatus(Enum):
    """Contains ticket statuses in lifecycle order."""

    new = "new"
    open = "open"
    in_progress = "in_progress"
    pending = "pending"
    resolved = "resolved"
    closed = "closed"


class TicketPriority(Enum):
    """Contains ticket priorities from low to high."""

    low = "low"
    normal = "normal"
    high = "high"
    urgent = "urgent"


class TicketEventType(Enum):
    """Contains the types of ticket events."""

    created = "created"
    assigned = "assigned"
    status_changed = "status_changed"
    commented = "commented"
    resolved = "resolved"
    closed = "closed"
