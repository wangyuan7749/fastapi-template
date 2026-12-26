"""Define the Ticket Events model."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base
from app.models.enums import TicketEventType, TicketStatus


class TicketEvent(Base):
    """Define the Ticket Events model."""

    __tablename__ = "ticket_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticket_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tickets.id"), index=True
    )
    actor_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    event_type: Mapped[TicketEventType] = mapped_column(
        Enum(TicketEventType),
        nullable=False,
        index=True,
    )
    old_status: Mapped[TicketStatus | None] = mapped_column(
        Enum(TicketStatus), nullable=True
    )
    new_status: Mapped[TicketStatus | None] = mapped_column(
        Enum(TicketStatus), nullable=True
    )
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(timezone.utc)
    )

    # Relationships
    ticket = relationship("Ticket", back_populates="events")
    actor = relationship("User")

    def __repr__(self) -> str:
        """Define the model representation."""
        return f"TicketEvent({self.id}, {self.event_type.name})"
