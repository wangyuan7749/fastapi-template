"""Define the Tickets model."""

from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base
from app.models.enums import TicketPriority, TicketStatus


class Ticket(Base):
    """Define the Tickets model."""

    __tablename__ = "tickets"
    __table_args__ = (
        ForeignKeyConstraint(
            ["customer_id", "device_id"],
            ["devices.customer_id", "devices.id"],
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticket_number: Mapped[str] = mapped_column(
        String(30), unique=True, index=True
    )
    customer_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("customers.id"), index=True
    )
    device_id: Mapped[int] = mapped_column(Integer, index=True)
    assignee_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus),
        nullable=False,
        server_default=TicketStatus.new.name,
        index=True,
    )
    priority: Mapped[TicketPriority] = mapped_column(
        Enum(TicketPriority),
        nullable=False,
        server_default=TicketPriority.normal.name,
        index=True,
    )
    sla_policy_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("sla_policies.id"), nullable=True, index=True
    )
    deadline: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    responded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    closed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    customer = relationship(
        "Customer",
        back_populates="customer_tickets",
        overlaps="device_tickets,device",
    )
    device = relationship(
        "Device",
        back_populates="device_tickets",
        overlaps="customer,customer_tickets",
    )
    sla_policy = relationship("SlaPolicy")
    assignee = relationship("User")
    events = relationship("TicketEvent", back_populates="ticket")

    def __repr__(self) -> str:
        """Define the model representation."""
        return f'Ticket({self.id}, "{self.ticket_number}")'
