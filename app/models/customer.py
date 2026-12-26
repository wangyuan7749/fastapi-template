"""Define the Customers model."""

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base


class Customer(Base):
    """Define the Customers model."""

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)

    # Relationships
    devices = relationship("Device", back_populates="customer")
    customer_tickets = relationship(
        "Ticket",
        back_populates="customer",
        overlaps="device,device_tickets",
    )

    def __repr__(self) -> str:
        """Define the model representation."""
        return f'Customer({self.id}, "{self.name}")'
