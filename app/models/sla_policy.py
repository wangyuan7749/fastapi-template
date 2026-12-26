"""Define the SLA Policies model."""

from sqlalchemy import Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.db import Base
from app.models.enums import TicketPriority


class SlaPolicy(Base):
    """Define the SLA Policies model."""

    __tablename__ = "sla_policies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    priority: Mapped[TicketPriority] = mapped_column(
        Enum(TicketPriority),
        nullable=False,
        index=True,
    )
    first_response_minutes: Mapped[int] = mapped_column(Integer)
    resolution_minutes: Mapped[int] = mapped_column(Integer)

    def __repr__(self) -> str:
        """Define the model representation."""
        return f'SlaPolicy({self.id}, "{self.name}")'
